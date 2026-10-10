#pragma once
// Emscripten without pthreads cannot construct std::thread; run the callable inline instead.
struct InlineThread
{
	template<class F> explicit InlineThread ( F&& f ) { f (); }
	void join () {}
};
