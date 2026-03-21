import React from 'react';
import { Link } from 'react-router-dom';
import '../styles/landing.css';

const LandingPage = () => {
  return (
    <div className="landing-container">
      {/* Background Animated Blobs */}
      <div className="blob blob-1"></div>
      <div className="blob blob-2"></div>
      <div className="blob blob-3"></div>

      {/* Main Content */}
      <div className="relative z-10 flex flex-col items-center justify-center min-h-screen px-4 py-20">
        
        {/* Glassmorphism Card */}
        <div className="glass-card text-center p-8 md:p-14 max-w-4xl mx-auto w-full">
          <div className="mb-6 flex justify-center">
            <div className="icon-pulse">
              <span className="text-6xl drop-shadow-2xl">👟</span>
            </div>
          </div>
          
          <h1 className="text-5xl md:text-7xl font-extrabold mb-6 tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-cyan-300 via-blue-500 to-purple-600 drop-shadow-lg">
            Shoe Store POS
          </h1>
          
          <p className="text-lg md:text-2xl text-gray-300 mb-10 mx-auto max-w-2xl font-light">
            O'z biznesingizni kelajak texnologiyalari bilan boshqaring. Savdo, ombor va mijozlar nazorati endi yanada aqlli va tezkor.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-6 justify-center items-center">
            <Link 
              to="/login" 
              className="premium-btn primary-btn flex items-center justify-center gap-2 group"
            >
              Tizimga Kirish
              <svg className="w-5 h-5 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 7l5 5m0 0l-5 5m5-5H6" />
              </svg>
            </Link>
            
            <a 
              href="#features" 
              className="premium-btn secondary-btn"
            >
              Imkoniyatlar
            </a>
          </div>
        </div>
        
        {/* Features Section */}
        <div id="features" className="mt-24 grid grid-cols-1 md:grid-cols-3 gap-8 w-full max-w-6xl">
          <div className="feature-card">
            <div className="feature-icon bg-blue-500/20 text-blue-400">📊</div>
            <h3 className="text-xl font-bold text-white mb-2">Real vaqt Dashbordi</h3>
            <p className="text-gray-400">Har bir sotuv va daromadni shu zahotiyoq go'zal grafiklarda kuzatib boring.</p>
          </div>
          <div className="feature-card">
            <div className="feature-icon bg-purple-500/20 text-purple-400">📦</div>
            <h3 className="text-xl font-bold text-white mb-2">Aqlli Ombor</h3>
            <p className="text-gray-400">O'lchamlar, ranglar va qoldiqlarni aniq hamda xatosiz nazorat qiling.</p>
          </div>
          <div className="feature-card">
            <div className="feature-icon bg-emerald-500/20 text-emerald-400">👥</div>
            <h3 className="text-xl font-bold text-white mb-2">Mijozlar Bazasi</h3>
            <p className="text-gray-400">Doimiy xaridorlarni aniqlang va savdoni oshiruvchi ma'lumotlarga ega bo'ling.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LandingPage;
