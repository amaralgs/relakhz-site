"""Textos escritos para o site (EN na raiz, PT-BR em /pt/).

Regras: nenhuma alegação médica (o teste vigia, nos dois idiomas), nada de "soa bem" como fato, nada
de promessa de efeito. O aviso médico vem de `claims.DISCLAIMER`.
"""
from __future__ import annotations

CONTACT = "contato@amaral.pro"
DEVELOPER = "Gilberto Amaral"

T = {
    "en": {
        "html_lang": "en", "name": "Relakhz Studios", "other_lang": "Português", "other_lang_short": "PT",
        "title": "Relakhz Studios — Sound for sleep, calm and focus",
        "desc": ("Relakhz Studios makes ambient audio for sleep, meditation, focus and nature soundscapes. "
                 "Pick a goal, choose a length and press play. Digitally engineered sound, with no "
                 "generative AI and no third-party samples."),
        "og": "Sound for sleep, calm and focus.",
        "nav_listen": "Listen", "nav_catalog": "Catalog", "nav_how": "How it is made", "nav_faq": "FAQ",
        "skip": "Skip to content",
        "kicker": "Ambient audio · digital audio engineering",
        "h1": "Sound for sleep, calm and focus.",
        "sub": ("Pick a goal, choose a length, press play. Short sessions here; the full-length tracks "
                "are on YouTube, with Spotify coming soon."),
        "sub_soon": ("Ambient audio for sleep, calm, focus and nature. Short web sessions are coming soon, and the "
                     "full-length tracks are on YouTube, with Spotify coming soon."),
        "faq_sessions_soon": ("So you can start in a second. The site will offer 5 to 50 minute sessions; the "
                              "full-length tracks live on the platforms."),
        "yt_nav": "YouTube", "yt_subscribe": "Subscribe on YouTube", "yt_hero": "Watch on YouTube",
        "hero_listen": "Listen now", "yt_album": "Full album on YouTube",
        "yt_next_any": "Want longer sound? The full-length tracks are free to play on YouTube.",
        "yt_next": "Want longer sound? {goal}: full tracks of {len} each, free to play on YouTube.",
        "yt_next_ended": "Session finished. Keep going with the full {goal} tracks, {len} each, on YouTube.",
        "yt_next_btn": "Open on YouTube",
        "listen_h2": "What do you want right now?",
        "goal_group": "Goal", "goal_desc": {
            "sleep": "A deep, warm, steady tone with slow chords underneath and a soft texture.",
            "calm": "Singing bowls and soft chords, with sparse distant chimes.",
            "focus": "Slow, soft electric-piano chords over a warm, continuous backdrop.",
            "nature": "Forest rain with soft chords underneath.",
        },
        "goal_names": {"sleep": "Sleep", "calm": "Calm", "focus": "Focus", "nature": "Nature"},
        "length": "Length", "minutes": "{n} min", "left": "left",
        "play": "Play", "pause": "Pause", "volume": "Volume",
        "pick_goal": "Choose a goal to begin.",
        "phones": "Best with headphones: this session has a binaural beat, which needs a separate signal in each ear.",
        "status": {
            "soon": "Sessions are coming soon.", "idle": "Ready.", "loading": "Loading…", "playing": "Playing.",
            "paused": "Paused.", "ended": "Session finished.",
            "error": "This session could not be played. Check your connection and try again.",
        },
        "catalog_h2": "The catalog",
        "catalog_lead": ("20 full-length tracks in four albums, now on YouTube, with Spotify coming soon. "
                         "Open a track, or play a whole album from start to finish."),
        "platforms": {"youtube": "YouTube", "spotify": "Spotify"},
        "soon": "coming soon",
        "how_h2": "How it is made",
        "how": [
            ("Digital audio engineering.", "Relakhz uses digital audio generation technologies, applying modern "
                                           "audio-engineering elements and techniques to arrive at the sounds and "
                                           "frequencies each goal calls for."),
            ("Checked, track by track.", "Every track goes through the same volume and quality checks before it "
                                         "is released."),
            ("Binaural beats.", "Sleep, Calm and Focus tracks use a binaural beat: each ear receives a slightly "
                                "different tone. It needs headphones."),
        ],
        "safety_h2": "Headphones and safety",
        "safety": [
            "Start with the volume low and raise it slowly.",
            "Do not listen while driving or operating machinery.",
            "A binaural beat needs headphones, and you may not notice it at all. It is not a promise of any effect.",
        ],
        "faq_h2": "Questions",
        "faq": [
            ("What is Relakhz Studios?",
             "An audio label for sleep, meditation, focus and nature soundscapes: 20 tracks in four albums, "
             "from 45 minutes to 2 hours long."),
            ("Is the audio made with AI?",
             "No generative AI is used to make the audio, and there are no third-party samples. The sounds "
             "are created with digital audio engineering."),
            ("What is a binaural beat, and do I need headphones?",
             "It is two slightly different tones, one in each ear. Headphones are needed, because each ear must "
             "get its own signal. You may not notice it, and it makes no promise of any effect."),
            ("Why are the sessions here short?",
             "So you can start in a second. The site offers 5 to 50 minute sessions; the full-length tracks live "
             "on the platforms."),
            ("Where can I hear the full tracks?",
             "On YouTube: the links are in the catalog. Spotify is coming soon."),
            ("Is this a medical product?",
             "No. It is for relaxation and general wellness listening only, and it is not a substitute for "
             "professional medical advice."),
            ("Does the site collect data?",
             "No. There are no accounts, cookies, analytics or third-party scripts, and nothing is stored in "
             "your browser."),
        ],
        "contact_h2": "Contact", "contact_p": "Questions or partnerships:",
        "footer_about": "About", "footer_privacy": "Privacy", "footer_home": "Home",
        "about_title": "About — Relakhz Studios",
        "about_desc": ("Relakhz Studios is an audio label for sleep, meditation, focus and nature soundscapes, "
                       "created with digital audio engineering."),
        "about_h1": "About Relakhz Studios",
        "about_p": [
            "Relakhz Studios is an audio label for sleep, meditation, focus and nature soundscapes. Four albums, "
            "20 tracks, made for streaming platforms and for this site.",
            "Everything you hear is created with digital audio engineering, with no generative-AI audio and no "
            "third-party samples.",
            "Developer: {dev}. Contact: {mail}.",
        ],
        "privacy_title": "Privacy — Relakhz Studios",
        "privacy_desc": ("This site collects no personal data: no accounts, cookies, analytics or third-party "
                         "scripts."),
        "privacy_h1": "Privacy",
        "privacy_p": [
            "This site collects no personal data. There are no accounts, no cookies, no analytics and no "
            "third-party scripts, fonts or embeds.",
            "The audio files are served from this same site. Nothing is stored in your browser.",
            "If you write to {mail}, your mail app sends the message and we only see what you send.",
            "Last updated: {date}.",
        ],
        "noscript": "This page plays its sessions with JavaScript. The catalog below works without it.",
    },
    "pt": {
        "html_lang": "pt-BR", "name": "Relakhz Studios", "other_lang": "English", "other_lang_short": "EN",
        "title": "Relakhz Studios — Sons para dormir, acalmar e focar",
        "desc": ("O Relakhz Studios faz áudio ambiente para dormir, meditar, focar e paisagens sonoras da natureza. "
                 "Escolha um objetivo, uma duração e dê play. Som criado com engenharia de áudio digital, "
                 "sem IA generativa e sem amostras de terceiros."),
        "og": "Sons para dormir, acalmar e focar.",
        "nav_listen": "Ouvir", "nav_catalog": "Catálogo", "nav_how": "Como é feito", "nav_faq": "Perguntas",
        "skip": "Ir para o conteúdo",
        "kicker": "Áudio ambiente · engenharia de áudio digital",
        "h1": "Sons para dormir, acalmar e focar.",
        "sub": ("Escolha um objetivo e uma duração e dê play. Sessões curtas aqui; as faixas completas "
                "estão no YouTube, e em breve no Spotify."),
        "sub_soon": ("Áudio ambiente para dormir, acalmar, focar e natureza. As sessões curtas do site chegam em "
                     "breve, e as faixas completas estão no YouTube, e em breve no Spotify."),
        "faq_sessions_soon": ("Para você começar em um segundo. O site vai oferecer sessões de 5 a 50 minutos; as "
                              "faixas completas ficam nas plataformas."),
        "yt_nav": "YouTube", "yt_subscribe": "Inscreva-se no YouTube", "yt_hero": "Ver no YouTube",
        "hero_listen": "Ouvir agora", "yt_album": "Álbum completo no YouTube",
        "yt_next_any": "Quer ouvir por mais tempo? As faixas completas estão no YouTube, de graça.",
        "yt_next": "Quer ouvir por mais tempo? {goal}: faixas completas de {len} cada, de graça no YouTube.",
        "yt_next_ended": "Sessão concluída. Continue com as faixas completas de {goal}, de {len} cada, no YouTube.",
        "yt_next_btn": "Abrir no YouTube",
        "listen_h2": "O que você quer agora?",
        "goal_group": "Objetivo", "goal_desc": {
            "sleep": "Um tom grave, quente e contínuo, com acordes lentos ao fundo e uma textura suave.",
            "calm": "Tigelas tibetanas e acordes suaves, com sinos distantes de vez em quando.",
            "focus": "Acordes suaves de piano elétrico, bem lentos, sobre um fundo morno e contínuo.",
            "nature": "Chuva na floresta, com acordes suaves ao fundo.",
        },
        "goal_names": {"sleep": "Dormir", "calm": "Acalmar", "focus": "Focar", "nature": "Natureza"},
        "length": "Duração", "minutes": "{n} min", "left": "restantes",
        "play": "Tocar", "pause": "Pausar", "volume": "Volume",
        "pick_goal": "Escolha um objetivo para começar.",
        "phones": "Melhor com fones de ouvido: esta sessão tem um batimento binaural, que precisa de um sinal separado em cada ouvido.",
        "status": {
            "soon": "Sessões em breve.", "idle": "Pronto.", "loading": "Carregando…", "playing": "Tocando.",
            "paused": "Pausado.", "ended": "Sessão encerrada.",
            "error": "Não foi possível tocar esta sessão. Verifique a conexão e tente de novo.",
        },
        "catalog_h2": "O catálogo",
        "catalog_lead": ("20 faixas completas em quatro álbuns, já no YouTube e em breve no Spotify. "
                         "Abra uma faixa ou toque um álbum inteiro, do começo ao fim."),
        "platforms": {"youtube": "YouTube", "spotify": "Spotify"},
        "soon": "em breve",
        "how_h2": "Como é feito",
        "how": [
            ("Engenharia de áudio digital.", "O Relakhz utiliza tecnologias de geração de áudio digital, aplicando "
                                             "elementos e técnicas modernas de engenharia de áudio para chegar aos "
                                             "sons e frequências desejados para cada objetivo."),
            ("Conferido, faixa por faixa.", "Toda faixa passa pelas mesmas verificações de volume e qualidade "
                                            "antes de ser lançada."),
            ("Batimentos binaurais.", "As faixas de Sleep, Calm e Focus usam um batimento binaural: cada ouvido "
                                      "recebe um tom ligeiramente diferente. Precisa de fones de ouvido."),
        ],
        "safety_h2": "Fones e segurança",
        "safety": [
            "Comece com o volume baixo e aumente devagar.",
            "Não ouça dirigindo nem operando máquinas.",
            "O batimento binaural precisa de fones, e você pode não percebê-lo. Não é promessa de efeito algum.",
        ],
        "faq_h2": "Perguntas",
        "faq": [
            ("O que é o Relakhz Studios?",
             "Um selo de áudio para dormir, meditar, focar e paisagens sonoras da natureza: 20 faixas em quatro "
             "álbuns, de 45 minutos a 2 horas."),
            ("O áudio é feito com IA?",
             "Não usamos IA generativa para criar o áudio, e não há amostras de terceiros. Os sons são criados "
             "com engenharia de áudio digital."),
            ("O que é um batimento binaural, e preciso de fones?",
             "São dois tons levemente diferentes, um em cada ouvido. Os fones são necessários, porque cada ouvido "
             "precisa do seu próprio sinal. Você pode não percebê-lo, e ele não promete efeito algum."),
            ("Por que as sessões daqui são curtas?",
             "Para você começar em um segundo. O site oferece sessões de 5 a 50 minutos; as faixas completas ficam "
             "nas plataformas."),
            ("Onde ouço as faixas completas?",
             "No YouTube: os links estão no catálogo. Em breve, também no Spotify."),
            ("Isto é um produto médico?",
             "Não. É só para escuta de relaxamento e bem-estar geral e não substitui orientação médica profissional."),
            ("O site coleta dados?",
             "Não. Não há contas, cookies, analytics nem scripts de terceiros, e nada fica guardado no seu navegador."),
        ],
        "contact_h2": "Contato", "contact_p": "Dúvidas ou parcerias:",
        "footer_about": "Sobre", "footer_privacy": "Privacidade", "footer_home": "Início",
        "about_title": "Sobre — Relakhz Studios",
        "about_desc": ("O Relakhz Studios é um selo de áudio para dormir, meditar, focar e paisagens sonoras da "
                       "natureza, criado com engenharia de áudio digital."),
        "about_h1": "Sobre o Relakhz Studios",
        "about_p": [
            "O Relakhz Studios é um selo de áudio para dormir, meditar, focar e paisagens sonoras da natureza. "
            "Quatro álbuns, 20 faixas, feitos para as plataformas de streaming e para este site.",
            "Tudo o que você ouve é criado com engenharia de áudio digital, sem áudio de IA generativa e sem "
            "amostras de terceiros.",
            "Desenvolvedor: {dev}. Contato: {mail}.",
        ],
        "privacy_title": "Privacidade — Relakhz Studios",
        "privacy_desc": ("Este site não coleta dados pessoais: sem contas, cookies, analytics nem scripts de "
                         "terceiros."),
        "privacy_h1": "Privacidade",
        "privacy_p": [
            "Este site não coleta dados pessoais. Não há contas, cookies, analytics nem scripts, fontes ou "
            "conteúdos incorporados de terceiros.",
            "Os arquivos de áudio são servidos pelo próprio site. Nada fica guardado no seu navegador.",
            "Se você escrever para {mail}, quem envia a mensagem é o seu aplicativo de e-mail e só vemos o que você enviar.",
            "Última atualização: {date}.",
        ],
        "noscript": "Esta página toca as sessões com JavaScript. O catálogo abaixo funciona sem ele.",
    },
}
