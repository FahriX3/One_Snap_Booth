<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0">
    <title>ONE SnaP booth - Photobooth Otomatis</title>
    <meta name="description" content="ONE SnaP booth - Photobooth otomatis dengan teknologi IoT, AI privacy protection, dan instant cloud upload.">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="assets/css/common.css">
    <style>
        /* ─── Landing Page Styles ─── */
        .landing-page {
            min-height: 100vh;
            min-height: 100dvh;
            background: linear-gradient(180deg, var(--primary-50) 0%, var(--white) 50%, var(--primary-50) 100%);
        }

        /* Header */
        .landing-header {
            padding: 20px 0;
            text-align: center;
        }

        .landing-logo {
            width: 100px;
            height: auto;
            margin: 0 auto;
            filter: drop-shadow(0 4px 12px rgba(30, 58, 138, 0.15));
            animation: fadeInDown 0.8s var(--ease-out);
        }

        /* Hero */
        .hero {
            text-align: center;
            padding: 32px 0 48px;
            animation: fadeIn 0.8s var(--ease-out) 0.2s both;
        }

        .hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: linear-gradient(135deg, var(--primary-600), var(--primary-500));
            color: var(--white);
            padding: 6px 16px;
            border-radius: var(--radius-full);
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.5px;
            text-transform: uppercase;
            margin-bottom: 20px;
            box-shadow: var(--shadow-blue);
        }

        .hero h1 {
            font-size: clamp(28px, 7vw, 44px);
            font-weight: 900;
            line-height: 1.15;
            color: var(--gray-900);
            margin-bottom: 16px;
            letter-spacing: -0.5px;
        }

        .hero h1 .text-gradient {
            background: linear-gradient(135deg, var(--primary-700), var(--primary-500));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .hero p {
            font-size: 15px;
            color: var(--gray-500);
            line-height: 1.7;
            max-width: 380px;
            margin: 0 auto;
        }

        /* Features */
        .features {
            padding: 24px 0 48px;
        }

        .features-title {
            text-align: center;
            font-size: 20px;
            font-weight: 800;
            color: var(--gray-800);
            margin-bottom: 24px;
        }

        .feature-list {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }

        .feature-card {
            background: var(--white);
            border: 1px solid var(--gray-100);
            border-radius: var(--radius-xl);
            padding: 20px;
            display: flex;
            gap: 16px;
            align-items: flex-start;
            box-shadow: var(--shadow-xs);
            transition: all var(--transition-normal);
            animation: fadeInUp 0.5s var(--ease-out) both;
        }

        .feature-card:nth-child(1) { animation-delay: 0.1s; }
        .feature-card:nth-child(2) { animation-delay: 0.2s; }
        .feature-card:nth-child(3) { animation-delay: 0.3s; }

        .feature-card:hover {
            box-shadow: var(--shadow-md);
            transform: translateY(-2px);
        }

        .feature-icon {
            width: 48px;
            height: 48px;
            border-radius: var(--radius-md);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            flex-shrink: 0;
        }

        .feature-card:nth-child(1) .feature-icon {
            background: linear-gradient(135deg, var(--primary-100), var(--primary-50));
        }
        .feature-card:nth-child(2) .feature-icon {
            background: linear-gradient(135deg, #dbeafe, #eff6ff);
        }
        .feature-card:nth-child(3) .feature-icon {
            background: linear-gradient(135deg, #e0f2fe, #f0f9ff);
        }

        .feature-info h3 {
            font-size: 15px;
            font-weight: 700;
            color: var(--gray-800);
            margin-bottom: 4px;
        }

        .feature-info p {
            font-size: 13px;
            color: var(--gray-500);
            line-height: 1.6;
        }

        /* Tech */
        .tech-section {
            padding: 32px 0;
            text-align: center;
        }

        .tech-title {
            font-size: 16px;
            font-weight: 700;
            color: var(--gray-800);
            margin-bottom: 16px;
        }

        .tech-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            justify-content: center;
        }

        .tech-tag {
            background: var(--white);
            border: 1px solid var(--gray-200);
            padding: 8px 16px;
            border-radius: var(--radius-full);
            font-size: 12px;
            font-weight: 600;
            color: var(--primary-700);
            transition: all var(--transition-normal);
        }

        .tech-tag:hover {
            background: var(--primary-600);
            color: var(--white);
            border-color: var(--primary-600);
            transform: translateY(-2px);
            box-shadow: var(--shadow-blue);
        }

        /* Footer */
        .landing-footer {
            text-align: center;
            padding: 24px 0;
            border-top: 1px solid var(--gray-100);
            margin-top: 16px;
        }

        .landing-footer p {
            font-size: 12px;
            color: var(--gray-400);
        }

        .landing-footer .heart {
            color: var(--danger);
        }

        /* Desktop */
        @media (min-width: 768px) {
            .container {
                max-width: 600px;
            }

            .feature-list {
                gap: 16px;
            }

            .feature-card {
                padding: 24px;
            }
        }
    </style>
</head>
<body>
    <div class="landing-page">
        <div class="container">
            <!-- Header -->
            <header class="landing-header">
                <img src="logo_transparant.png" alt="ONE SnaP booth" class="landing-logo" id="logo">
            </header>

            <!-- Hero -->
            <section class="hero" id="hero">
                <div class="hero-badge">⚡ AI-POWERED PHOTOBOOTH</div>
                <h1>Photobooth Otomatis <span class="text-gradient">Masa Depan</span></h1>
                <p>Ambil foto dengan remote control, langsung terkirim ke cloud, dan terlindungi dengan sistem privasi berbasis AI</p>
            </section>

            <!-- Features -->
            <section class="features" id="features">
                <h2 class="features-title">Fitur Unggulan</h2>
                <div class="feature-list">
                    <div class="feature-card">
                        <div class="feature-icon">📸</div>
                        <div class="feature-info">
                            <h3>Remote Control System</h3>
                            <p>Kontrol photobooth dari jarak jauh. Cukup tekan tombol, foto langsung terambil secara otomatis!</p>
                        </div>
                    </div>
                    <div class="feature-card">
                        <div class="feature-icon">⚡</div>
                        <div class="feature-info">
                            <h3>Instant Cloud Upload</h3>
                            <p>Setiap foto yang diambil langsung terkirim ke server real-time. Tersimpan aman dan bisa diakses kapan saja.</p>
                        </div>
                    </div>
                    <div class="feature-card">
                        <div class="feature-icon">🛡️</div>
                        <div class="feature-info">
                            <h3>AI Privacy Protection</h3>
                            <p>Sistem AI mendeteksi keberadaan user. Saat meninggalkan area, akses foto otomatis ditutup untuk keamanan.</p>
                        </div>
                    </div>
                </div>
            </section>

            <!-- Tech -->
            <section class="tech-section" id="tech">
                <h3 class="tech-title">Teknologi yang Digunakan</h3>
                <div class="tech-tags">
                    <span class="tech-tag">AI Detection</span>
                    <span class="tech-tag">IoT Remote</span>
                    <span class="tech-tag">Cloud Server</span>
                    <span class="tech-tag">QR Security</span>
                    <span class="tech-tag">Real-time</span>
                </div>
            </section>

            <!-- Footer -->
            <footer class="landing-footer">
                <p>Made with <span class="heart">❤</span> for ONE SnaP booth</p>
                <p style="margin-top: 4px;">Photobooth Otomatis Masa Depan</p>
            </footer>
        </div>
    </div>
</body>
</html>