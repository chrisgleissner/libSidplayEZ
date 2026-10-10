// Render-throughput benchmark shared by libSidplayEZ and upstream libsidplayfp.
//
// Built twice by build.sh: with -DBENCH_EZ against this repository's src/, and
// without it against an installed upstream libsidplayfp v3 + libresidfp.
//
// usage: bench <tune.sid> <song (1-based, 0 = default)> <seconds> <romdir> [mode]
//   libSidplayEZ: mode = filter (default) | nofilter   (the useFilter template of setTuneNumber)
//   upstream:     mode = resample (default, RESAMPLE_INTERPOLATE) | interpolate | sidlite
//
// Environment (libSidplayEZ only):
//   DUMP=<file>        write the rendered audio as interleaved float32 L/R
//   TRACE_ROUTING=1    report on stderr which filter routing bits ($D417 & 7) the tune used
//
// Output: one JSON line on stdout. Instructions and cycles are user-space hardware
// counters (perf_event_open) around the render loop only; tune load, table building
// and power-on emulation are reported separately as init time.

#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iterator>
#include <memory>
#include <string>
#include <vector>

#include <linux/perf_event.h>
#include <sys/ioctl.h>
#include <sys/resource.h>
#include <sys/syscall.h>
#include <unistd.h>

#ifdef BENCH_EZ
	#include "EZ/player.h"
	#include "EZ/shared-config.h"
#else
	#include <sidplayfp/sidplayfp.h>
	#include <sidplayfp/SidConfig.h>
	#include <sidplayfp/SidInfo.h>
	#include <sidplayfp/SidTune.h>
	#include <sidplayfp/SidTuneInfo.h>
	#include <sidplayfp/builders/residfp.h>
	#include <sidplayfp/builders/sidlite.h>
#endif

static constexpr uint32_t kRate = 48000;

static std::vector<uint8_t> readFile ( const std::string& p )
{
	std::ifstream in ( p, std::ios::binary );
	return { std::istreambuf_iterator<char> ( in ), std::istreambuf_iterator<char> () };
}

// One user-space hardware counter for the calling thread
struct Counter
{
	int fd = -1;
	explicit Counter ( uint64_t config )
	{
		perf_event_attr a{};
		a.type = PERF_TYPE_HARDWARE;
		a.size = sizeof ( a );
		a.config = config;
		a.disabled = 1;
		a.exclude_kernel = 1;
		a.exclude_hv = 1;
		fd = int ( syscall ( SYS_perf_event_open, &a, 0, -1, -1, 0 ) );
	}
	void start () { if ( fd >= 0 ) { ioctl ( fd, PERF_EVENT_IOC_RESET, 0 ); ioctl ( fd, PERF_EVENT_IOC_ENABLE, 0 ); } }
	uint64_t stop ()
	{
		uint64_t v = 0;
		if ( fd >= 0 ) { ioctl ( fd, PERF_EVENT_IOC_DISABLE, 0 ); if ( read ( fd, &v, sizeof v ) != sizeof v ) v = 0; }
		return v;
	}
};

static double cpuSeconds ()
{
	rusage r{};
	getrusage ( RUSAGE_SELF, &r );
	return r.ru_utime.tv_sec + r.ru_utime.tv_usec * 1e-6 + r.ru_stime.tv_sec + r.ru_stime.tv_usec * 1e-6;
}

static double wallSeconds ()
{
	return std::chrono::duration<double> ( std::chrono::steady_clock::now ().time_since_epoch () ).count ();
}

int main ( int argc, char** argv )
{
	if ( argc < 5 )
	{
		std::fprintf ( stderr, "usage: bench <tune> <song> <seconds> <romdir> [mode]\n" );
		return 2;
	}
	const std::string tunePath = argv[ 1 ];
	const unsigned song = unsigned ( std::atoi ( argv[ 2 ] ) );
	const double seconds = std::atof ( argv[ 3 ] );
	const std::string romDir = argv[ 4 ];

	static auto kernal = readFile ( romDir + "/kernal.901227-03.bin" );
	static auto basic = readFile ( romDir + "/basic.901226-01.bin" );
	static auto chargen = readFile ( romDir + "/characters.901225-01.bin" );

	const size_t wantFrames = size_t ( seconds * kRate );
	double sumSq = 0.0;
	size_t frames = 0;
	int chips = 0;
	unsigned timerA = 0;

	Counter instr ( PERF_COUNT_HW_INSTRUCTIONS ), cycles ( PERF_COUNT_HW_CPU_CYCLES );

	const double initWall0 = wallSeconds ();
	const double initCpu0 = cpuSeconds ();

#ifdef BENCH_EZ
	const std::string mode = argc > 5 ? argv[ 5 ] : "filter";
	const char* engine = "libSidplayEZ";

	// An empty shared config: no chip profiles, overrides or digi maps, so the
	// engine runs with its built-in defaults
	auto shared = std::make_shared<libsidplayEZ::SharedPlayerConfig> ();
	libsidplayEZ::Player player;
	player.setSharedConfig ( shared );
	player.setRoms ( kernal.data (), basic.data (), chargen.data () );
	player.setSamplerate ( int ( kRate ) );
	if ( ! player.loadSidFile ( tunePath.c_str () ) ) { std::fprintf ( stderr, "load failed\n" ); return 1; }
	if ( ! player.setTuneNumber ( song, mode != "nofilter" ) ) { std::fprintf ( stderr, "setTuneNumber failed\n" ); return 1; }
	chips = player.getNumChips ();
	const double initWall = wallSeconds () - initWall0, initCpu = cpuSeconds () - initCpu0;

	constexpr size_t kBlock = 960;	// 20 ms at 48 kHz, close to upstream's 20000-cycle play() calls
	std::vector<float> L ( kBlock ), R ( kBlock );

	const bool traceRouting = std::getenv ( "TRACE_ROUTING" ) != nullptr;
	unsigned routedOr = 0;
	FILE* dump = std::getenv ( "DUMP" ) ? std::fopen ( std::getenv ( "DUMP" ), "wb" ) : nullptr;

	const double w0 = wallSeconds (), c0 = cpuSeconds ();
	instr.start (); cycles.start ();
	while ( frames < wantFrames )
	{
		const auto n = player.runEmulation ( L, R, {} );
		if ( n == 0 || player.isJammed () )
			break;

		if ( traceRouting )
		{
			for ( int c = 0; c < chips; ++c )
			{
				uint8_t regs[ 32 ];
				if ( player.getSidStatus ( c, regs ) )
					routedOr |= regs[ 0x17 ] & 0x07;
			}
		}
		if ( dump )
		{
			std::fwrite ( L.data (), sizeof ( float ), n, dump );
			std::fwrite ( R.data (), sizeof ( float ), n, dump );
		}
		for ( size_t i = 0; i < n; ++i )
			sumSq += 0.5 * ( double ( L[ i ] ) * L[ i ] + double ( R[ i ] ) * R[ i ] );
		frames += n;
	}
	const uint64_t ins = instr.stop (), cyc = cycles.stop ();
	const double renderWall = wallSeconds () - w0, renderCpu = cpuSeconds () - c0;

	if ( dump )
		std::fclose ( dump );
	if ( traceRouting )
		std::fprintf ( stderr, "routedOr=%u\n", routedOr );
	// The EZ facade does not expose CIA 1 timer A; it stays 0
#else
	const std::string mode = argc > 5 ? argv[ 5 ] : "resample";
	const bool sidlite = mode == "sidlite";
	const char* engine = sidlite ? "libsidplayfp-sidlite" : "libsidplayfp";

	// Configured like libsidplayfp-wasm's bindings.cpp, so native and WASM runs are comparable
	ReSIDfpBuilder rb ( "bench" );
	SIDLiteBuilder lb ( "bench" );
	sidplayfp player;
	SidConfig cfg;
	cfg.frequency = kRate;
	cfg.sidEmulation = sidlite ? static_cast<sidbuilder*> ( &lb ) : static_cast<sidbuilder*> ( &rb );
	cfg.samplingMethod = mode == "interpolate" ? SidConfig::INTERPOLATE : SidConfig::RESAMPLE_INTERPOLATE;
	cfg.digiBoost = true;
	cfg.powerOnDelay = SidConfig::MAX_POWER_ON_DELAY;
	if ( ! player.config ( cfg ) ) { std::fprintf ( stderr, "config: %s\n", player.error () ); return 1; }
	player.setRoms ( kernal.data (), basic.data (), chargen.data () );
	auto bytes = readFile ( tunePath );
	SidTune tune ( bytes.data (), uint32_t ( bytes.size () ) );
	if ( ! tune.getStatus () ) { std::fprintf ( stderr, "tune: %s\n", tune.statusString () ); return 1; }
	tune.selectSong ( song );
	if ( ! player.load ( &tune ) ) { std::fprintf ( stderr, "load: %s\n", player.error () ); return 1; }
	if ( ! player.reset () ) { std::fprintf ( stderr, "reset: %s\n", player.error () ); return 1; }
	player.initMixer ( true );
	chips = int ( player.installedSIDs () );
	const double initWall = wallSeconds () - initWall0, initCpu = cpuSeconds () - initCpu0;

	std::vector<short> mix ( 8192 );
	const double w0 = wallSeconds (), c0 = cpuSeconds ();
	instr.start (); cycles.start ();
	int empties = 0;
	while ( frames < wantFrames )
	{
		const int produced = player.play ( 20000 );
		if ( produced < 0 ) break;
		if ( produced == 0 ) { if ( ++empties > 64 ) break; continue; }
		empties = 0;
		if ( mix.size () < size_t ( produced ) * 2 ) mix.resize ( size_t ( produced ) * 2 );
		const unsigned written = player.mix ( mix.data (), unsigned ( produced ) );
		for ( unsigned i = 0; i < written; ++i )
		{
			const double v = mix[ i ] / 32768.0;
			sumSq += 0.5 * v * v;
		}
		frames += written / 2;
	}
	const uint64_t ins = instr.stop (), cyc = cycles.stop ();
	const double renderWall = wallSeconds () - w0, renderCpu = cpuSeconds () - c0;
	timerA = player.getCia1TimerA ();
#endif

	const double rms = std::sqrt ( sumSq / double ( frames ? frames : 1 ) );
	const double audio = double ( frames ) / kRate;
	rusage ru{};
	getrusage ( RUSAGE_SELF, &ru );

	std::printf ( "{\"engine\":\"%s\",\"mode\":\"%s\",\"chips\":%d,\"audioSec\":%.3f,\"initWallMs\":%.3f,\"initCpuMs\":%.3f,"
				  "\"renderWallMs\":%.3f,\"renderCpuMs\":%.3f,\"instructions\":%llu,\"cycles\":%llu,\"rms\":%.6f,\"cia1TimerA\":%u,\"maxRssMB\":%.1f}\n",
				  engine, mode.c_str (), chips, audio, initWall * 1e3, initCpu * 1e3, renderWall * 1e3, renderCpu * 1e3,
				  (unsigned long long)ins, (unsigned long long)cyc, rms, timerA, ru.ru_maxrss / 1024.0 );
	return 0;
}
