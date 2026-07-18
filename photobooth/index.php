<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ONE SnaP booth - Photobooth Otomatis dengan AI Privacy Protection</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700;800&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        :root {
            --bg-dark: #0a0e27;
            --bg-card: #141830;
            --accent-primary: #3b82f6;
            --accent-secondary: #8b5cf6;
            --accent-pink: #ec4899;
            --text-primary: #ffffff;
            --text-secondary: #94a3b8;
            --glow: rgba(59, 130, 246, 0.3);
        }

        body {
            font-family: 'Outfit', sans-serif;
            background: var(--bg-dark);
            color: var(--text-primary);
            overflow-x: hidden;
            line-height: 1.6;
        }

        /* Animated background */
        .bg-animation {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
            background: 
                radial-gradient(circle at 20% 30%, rgba(59, 130, 246, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 80% 70%, rgba(139, 92, 246, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 50% 50%, rgba(236, 72, 153, 0.05) 0%, transparent 70%);
        }

        .grain {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            opacity: 0.03;
            z-index: -1;
            background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 400 400' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)'/%3E%3C/svg%3E");
            animation: grain 8s steps(10) infinite;
        }

        @keyframes grain {
            0%, 100% { transform: translate(0, 0); }
            10% { transform: translate(-5%, -10%); }
            20% { transform: translate(-15%, 5%); }
            30% { transform: translate(7%, -25%); }
            40% { transform: translate(-5%, 25%); }
            50% { transform: translate(-15%, 10%); }
            60% { transform: translate(15%, 0%); }
            70% { transform: translate(0%, 15%); }
            80% { transform: translate(3%, 35%); }
            90% { transform: translate(-10%, 10%); }
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 0 2rem;
        }

        /* Header */
        header {
            padding: 2rem 0;
            position: relative;
            z-index: 10;
        }

        .logo-container {
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 1rem;
            animation: fadeInDown 1s ease-out;
        }

        .logo {
            width: 280px;
            height: auto;
            filter: drop-shadow(0 0 30px var(--glow));
            animation: float 6s ease-in-out infinite;
        }

        @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-20px); }
        }

        @keyframes fadeInDown {
            from {
                opacity: 0;
                transform: translateY(-30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        /* Hero Section */
        .hero {
            text-align: center;
            padding: 4rem 0 6rem;
            animation: fadeIn 1.2s ease-out 0.3s both;
        }

        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }

        .hero h1 {
            font-size: clamp(2.5rem, 8vw, 5rem);
            font-weight: 800;
            line-height: 1.1;
            margin-bottom: 1.5rem;
            background: linear-gradient(135deg, #fff 0%, var(--accent-primary) 50%, var(--accent-secondary) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            animation: slideUp 1s ease-out 0.5s both;
        }

        @keyframes slideUp {
            from {
                opacity: 0;
                transform: translateY(30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .hero p {
            font-size: clamp(1.1rem, 2vw, 1.4rem);
            color: var(--text-secondary);
            max-width: 800px;
            margin: 0 auto 3rem;
            animation: slideUp 1s ease-out 0.7s both;
        }

        .tagline {
            display: inline-block;
            background: linear-gradient(90deg, var(--accent-primary), var(--accent-pink));
            padding: 0.5rem 1.5rem;
            border-radius: 50px;
            font-family: 'Space Mono', monospace;
            font-size: 0.9rem;
            margin-bottom: 2rem;
            animation: slideUp 1s ease-out 0.9s both;
            box-shadow: 0 0 30px rgba(59, 130, 246, 0.3);
        }

        /* Features Grid */
        .features {
            padding: 4rem 0;
        }

        .features-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
            gap: 2rem;
            margin-top: 3rem;
        }

        .feature-card {
            background: var(--bg-card);
            padding: 2.5rem;
            border-radius: 24px;
            border: 1px solid rgba(255, 255, 255, 0.05);
            position: relative;
            overflow: hidden;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            animation: fadeInUp 0.8s ease-out both;
        }

        .feature-card:nth-child(1) { animation-delay: 0.2s; }
        .feature-card:nth-child(2) { animation-delay: 0.4s; }
        .feature-card:nth-child(3) { animation-delay: 0.6s; }

        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(40px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .feature-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, var(--accent-primary), var(--accent-pink));
            transform: scaleX(0);
            transform-origin: left;
            transition: transform 0.4s ease;
        }

        .feature-card:hover {
            transform: translateY(-8px);
            border-color: rgba(59, 130, 246, 0.3);
            box-shadow: 0 20px 60px rgba(59, 130, 246, 0.2);
        }

        .feature-card:hover::before {
            transform: scaleX(1);
        }

        .feature-icon {
            width: 70px;
            height: 70px;
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2rem;
            margin-bottom: 1.5rem;
            transition: transform 0.4s ease;
        }

        .feature-icon svg {
            width: 36px;
            height: 36px;
        }

        .feature-card:hover .feature-icon {
            transform: scale(1.1) rotate(5deg);
        }

        .feature-card:nth-child(1) .feature-icon {
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(59, 130, 246, 0.05));
        }

        .feature-card:nth-child(2) .feature-icon {
            background: linear-gradient(135deg, rgba(139, 92, 246, 0.2), rgba(139, 92, 246, 0.05));
        }

        .feature-card:nth-child(3) .feature-icon {
            background: linear-gradient(135deg, rgba(236, 72, 153, 0.2), rgba(236, 72, 153, 0.05));
        }

        .feature-card h3 {
            font-size: 1.5rem;
            font-weight: 700;
            margin-bottom: 1rem;
        }

        .feature-card p {
            color: var(--text-secondary);
            line-height: 1.8;
        }

        /* Tech Stack Section */
        .tech-section {
            padding: 6rem 0;
            text-align: center;
        }

        .section-title {
            font-size: clamp(2rem, 5vw, 3.5rem);
            font-weight: 800;
            margin-bottom: 1rem;
            background: linear-gradient(135deg, var(--text-primary), var(--accent-primary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .tech-badges {
            display: flex;
            flex-wrap: wrap;
            gap: 1rem;
            justify-content: center;
            margin-top: 3rem;
        }

        .tech-badge {
            background: var(--bg-card);
            padding: 1rem 2rem;
            border-radius: 50px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            font-family: 'Space Mono', monospace;
            font-size: 0.9rem;
            transition: all 0.3s ease;
            animation: fadeIn 0.8s ease-out both;
        }

        .tech-badge:nth-child(1) { animation-delay: 0.1s; }
        .tech-badge:nth-child(2) { animation-delay: 0.2s; }
        .tech-badge:nth-child(3) { animation-delay: 0.3s; }
        .tech-badge:nth-child(4) { animation-delay: 0.4s; }
        .tech-badge:nth-child(5) { animation-delay: 0.5s; }

        .tech-badge:hover {
            background: linear-gradient(135deg, var(--accent-primary), var(--accent-secondary));
            transform: translateY(-4px);
            box-shadow: 0 10px 30px rgba(59, 130, 246, 0.3);
        }

        /* Privacy Section */
        .privacy-section {
            padding: 4rem 0;
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.05), rgba(139, 92, 246, 0.05));
            border-radius: 32px;
            margin: 4rem 0;
        }

        .privacy-content {
            max-width: 900px;
            margin: 0 auto;
            text-align: center;
            padding: 3rem 2rem;
        }

        .privacy-icon {
            font-size: 4rem;
            margin-bottom: 2rem;
            animation: pulse 2s ease-in-out infinite;
        }

        .privacy-icon svg {
            width: 80px;
            height: 80px;
            stroke: var(--accent-primary);
        }

        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.1); }
        }

        .privacy-content h2 {
            font-size: clamp(2rem, 4vw, 3rem);
            margin-bottom: 1.5rem;
            background: linear-gradient(135deg, var(--accent-primary), var(--accent-pink));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .privacy-content p {
            font-size: 1.2rem;
            color: var(--text-secondary);
            line-height: 1.8;
        }

        /* Footer */
        footer {
            text-align: center;
            padding: 3rem 0;
            border-top: 1px solid rgba(255, 255, 255, 0.05);
            margin-top: 4rem;
        }

        footer p {
            color: var(--text-secondary);
            font-family: 'Space Mono', monospace;
        }

        .footer-heart {
            color: var(--accent-pink);
            animation: heartbeat 1.5s ease-in-out infinite;
        }

        @keyframes heartbeat {
            0%, 100% { transform: scale(1); }
            25% { transform: scale(1.2); }
            50% { transform: scale(1); }
        }

        /* Responsive */
        @media (max-width: 768px) {
            .container {
                padding: 0 1.5rem;
            }

            .hero {
                padding: 2rem 0 4rem;
            }

            .features-grid {
                grid-template-columns: 1fr;
            }

            .logo {
                width: 200px;
            }
        }

        /* Scroll animations */
        .scroll-reveal {
            opacity: 0;
            transform: translateY(30px);
            transition: all 0.8s ease;
        }

        .scroll-reveal.active {
            opacity: 1;
            transform: translateY(0);
        }
    </style>
</head>
<body>
    <div class="bg-animation"></div>
    <div class="grain"></div>

    <div class="container">
        <header>
            <div class="logo-container">
                <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 500 400'%3E%3Cdefs%3E%3ClinearGradient id='grad' x1='0%25' y1='0%25' x2='100%25' y2='100%25'%3E%3Cstop offset='0%25' style='stop-color:%231e3a8a;stop-opacity:1'/%3E%3Cstop offset='100%25' style='stop-color:%233b82f6;stop-opacity:1'/%3E%3C/linearGradient%3E%3C/defs%3E%3C!-- ONE text --%3E%3Ctext x='50' y='120' font-family='Arial, sans-serif' font-size='60' font-weight='300' fill='%231e3a8a' letter-spacing='2'%3EONE%3C/text%3E%3C!-- Sparkle --%3E%3Cpath d='M 350 80 L 360 100 L 380 110 L 360 120 L 350 140 L 340 120 L 320 110 L 340 100 Z' fill='%233b82f6'/%3E%3C!-- SnaP text with gradient --%3E%3Ctext x='50' y='230' font-family='Arial, sans-serif' font-size='120' font-weight='900' fill='url(%23grad)' letter-spacing='-2'%3ESnaP%3C/text%3E%3C!-- booth text --%3E%3Ctext x='50' y='320' font-family='Arial, sans-serif' font-size='70' font-weight='700' fill='%231e3a8a'%3Ebooth%3C/text%3E%3C/svg%3E" alt="ONE SnaP booth" class="logo">
            </div>
        </header>

        <section class="hero">
            <span class="tagline">AI-POWERED PHOTOBOOTH</span>
            <h1>Photobooth Otomatis dengan Teknologi Masa Depan</h1>
            <p>Ambil foto dengan remote control, langsung terkirim ke server, dan terlindungi dengan sistem privasi berbasis AI yang canggih</p>
        </section>

        <section class="features">
            <div class="features-grid">
                <div class="feature-card">
                    <div class="feature-icon">
                        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"></path>
                            <circle cx="12" cy="13" r="3"></circle>
                        </svg>
                    </div>
                    <h3>Remote Control System</h3>
                    <p>Kontrol photobooth dari jarak jauh dengan sistem remote yang mudah digunakan. Cukup tekan tombol, dan foto langsung terambil secara otomatis!</p>
                </div>

                <div class="feature-card">
                    <div class="feature-icon">
                        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                        </svg>
                    </div>
                    <h3>Instant Server Upload</h3>
                    <p>Setiap foto yang diambil langsung terkirim ke server secara real-time. Tidak perlu menunggu, semua tersimpan aman dan bisa diakses kapan saja.</p>
                </div>

                <div class="feature-card">
                    <div class="feature-icon">
                        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
                        </svg>
                    </div>
                    <h3>AI Privacy Protection</h3>
                    <p>Sistem AI mendeteksi keberadaan user di lokasi. Ketika user meninggalkan area, QR code otomatis ditutup untuk mencegah akses tidak sah ke foto mereka.</p>
                </div>
            </div>
        </section>

        <section class="privacy-section scroll-reveal">
            <div class="privacy-content">
                <div class="privacy-icon">
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
                        <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
                    </svg>
                </div>
                <h2>Keamanan & Privasi Terjamin</h2>
                <p>Dengan teknologi AI detection, sistem kami memastikan bahwa foto-foto Anda hanya bisa diakses oleh Anda. Begitu Anda meninggalkan lokasi photobooth, akses otomatis ditutup. Pengunjung lain tidak akan bisa melihat atau mengunduh foto Anda!</p>
            </div>
        </section>

        <section class="tech-section scroll-reveal">
            <h2 class="section-title">Teknologi yang Kami Gunakan</h2>
            <div class="tech-badges">
                <div class="tech-badge">AI Detection</div>
                <div class="tech-badge">IoT Remote Control</div>
                <div class="tech-badge">Cloud Server</div>
                <div class="tech-badge">QR Code Security</div>
                <div class="tech-badge">Real-time Processing</div>
            </div>
        </section>

        <footer>
            <p>Made with <span class="footer-heart"><3</span> for ONE SnaP booth</p>
            <p style="margin-top: 0.5rem; font-size: 0.9rem;">Photobooth Otomatis Masa Depan</p>
        </footer>
    </div>

    <script>
        // Scroll reveal animation
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -100px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('active');
                }
            });
        }, observerOptions);

        document.querySelectorAll('.scroll-reveal').forEach(element => {
            observer.observe(element);
        });

        // Smooth scroll behavior
        document.documentMode.scrollBehavior = 'smooth';
    </script>
</body>
</html>