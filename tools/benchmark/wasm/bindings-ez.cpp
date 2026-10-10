// Minimal embind wrapper around libsidplayEZ::Player, for size and speed measurement only.
#include <emscripten/bind.h>
#include <emscripten/val.h>

#include <memory>
#include <vector>

#include "EZ/player.h"
#include "EZ/shared-config.h"

namespace
{
std::vector<uint8_t> g_tuneBytes;

void loadFromMemory ( const char*, std::vector<uint8_t>& buffer ) { buffer = g_tuneBytes; }

std::vector<uint8_t> toBytes ( const emscripten::val& v ) { return emscripten::convertJSArrayToNumberVector<uint8_t> ( v ); }
}

class EzContext
{
public:
	EzContext () { player.setSharedConfig ( std::make_shared<libsidplayEZ::SharedPlayerConfig> () ); player.setSamplerate ( 48000 ); }

	void setRoms ( emscripten::val k, emscripten::val b, emscripten::val c )
	{
		kernal = toBytes ( k ); basic = toBytes ( b ); chargen = toBytes ( c );
		player.setRoms ( kernal.data (), basic.data (), chargen.data () );
	}

	bool load ( emscripten::val bytes, unsigned song )
	{
		g_tuneBytes = toBytes ( bytes );
		return player.loadSidFile ( loadFromMemory, "/tune.sid" ) && player.setTuneNumber ( song );
	}

	// Renders `frames` stereo frames and returns an interleaved Float32Array view (valid until the next call)
	emscripten::val render ( unsigned frames )
	{
		L.resize ( frames ); R.resize ( frames ); out.resize ( frames * 2 );
		const auto n = player.runEmulation ( L, R, {} );
		for ( size_t i = 0; i < n; ++i ) { out[ 2 * i ] = L[ i ]; out[ 2 * i + 1 ] = R[ i ]; }
		return emscripten::val ( emscripten::typed_memory_view ( size_t ( n ) * 2, out.data () ) );
	}

	int chips () const { return player.getNumChips (); }

private:
	libsidplayEZ::Player	player;
	std::vector<uint8_t>	kernal, basic, chargen;
	std::vector<float>		L, R, out;
};

EMSCRIPTEN_BINDINGS ( libsidplayez )
{
	emscripten::class_<EzContext> ( "EzContext" )
		.constructor<> ()
		.function ( "setRoms", &EzContext::setRoms )
		.function ( "load", &EzContext::load )
		.function ( "render", &EzContext::render )
		.function ( "chips", &EzContext::chips );
}
