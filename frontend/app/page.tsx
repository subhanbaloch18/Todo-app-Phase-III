import Link from 'next/link';

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      {/* Hero Section */}
      <div className="flex flex-col items-center justify-center min-h-screen px-4 sm:px-6 lg:px-8">
        <div className="max-w-3xl mx-auto text-center">
          {/* Logo/Brand */}
          <div className="mb-8">
            <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-slate-700 to-slate-900 rounded-2xl shadow-lg mb-4">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
              </svg>
            </div>
          </div>

          {/* Headline */}
          <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 mb-6 leading-tight">
            TaskFlow
          </h1>

          {/* Subheadline */}
          <p className="text-xl sm:text-2xl text-gray-600 mb-4 font-light">
            Organize your work, simplify your life
          </p>

          <p className="text-base sm:text-lg text-gray-500 mb-12 max-w-2xl mx-auto">
            A modern task management platform designed for professionals who value simplicity and efficiency
          </p>

          {/* CTA Buttons */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <Link
              href="/auth/sign-up"
              className="w-full sm:w-auto px-8 py-3.5 bg-slate-900 text-white text-base font-medium rounded-lg hover:bg-slate-800 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
            >
              Get Started
            </Link>
            <Link
              href="/auth/sign-in"
              className="w-full sm:w-auto px-8 py-3.5 bg-white text-slate-900 text-base font-medium rounded-lg hover:bg-gray-50 transition-all duration-200 shadow-md hover:shadow-lg border border-gray-200"
            >
              Sign In
            </Link>
          </div>

          {/* Feature Pills */}
          <div className="mt-16 flex flex-wrap justify-center gap-3">
            <span className="px-4 py-2 bg-white rounded-full text-sm text-gray-600 shadow-sm border border-gray-200">
              ✓ Secure & Private
            </span>
            <span className="px-4 py-2 bg-white rounded-full text-sm text-gray-600 shadow-sm border border-gray-200">
              ✓ Multi-User Support
            </span>
            <span className="px-4 py-2 bg-white rounded-full text-sm text-gray-600 shadow-sm border border-gray-200">
              ✓ Real-Time Sync
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}