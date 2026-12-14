// CookieConsent configuration for kinesiologiastudio.it
window.CookieConsent = window.CookieConsent || {};

// Initialize CookieConsent library
(function() {
  // Libreria vanilla-cookieconsent 3.0.1 (pacchetto npm: il vecchio indirizzo
  // /gh/orestbida/cookieconsent@3.0.1/cookieconsent.umd.js rispondeva 404 e il
  // banner non è mai comparso). Serve anche il suo CSS.
  const css = document.createElement('link');
  css.rel = 'stylesheet';
  css.href = 'https://cdn.jsdelivr.net/npm/vanilla-cookieconsent@3.0.1/dist/cookieconsent.css';
  document.head.appendChild(css);
  const script = document.createElement('script');
  script.src = 'https://cdn.jsdelivr.net/npm/vanilla-cookieconsent@3.0.1/dist/cookieconsent.umd.js';
  script.onload = function() {
    // Configure CookieConsent
    CookieConsent.run({
      onFirstConsent: loadGoogleTag,
      onConsent: loadGoogleTag,
      onChange: loadGoogleTag,
      categories: {
        necessary: {
          services: {
            cloudflare: {}
          }
        },
        marketing: {}
      },
      language: {
        default: 'it',
        translations: {
          it: {
            consentModal: {
              title: 'Gestione dei cookie',
              description: 'Utilizziamo cookie essenziali e di marketing per offrirti la migliore esperienza. Puoi accettare o rifiutare i cookie di marketing.',
              acceptAllBtn: 'Accetta tutto',
              acceptNecessaryBtn: 'Solo essenziali',
              showPreferencesBtn: 'Gestisci preferenze'
            },
            preferencesModal: {
              title: 'Preferenze cookie',
              acceptAllBtn: 'Accetta tutto',
              acceptNecessaryBtn: 'Solo essenziali',
              savePreferencesBtn: 'Salva preferenze',
              sections: [
                {
                  title: 'Cookie essenziali',
                  description: 'Necessari al funzionamento del sito',
                  linkedCategory: 'necessary'
                },
                {
                  title: 'Cookie di marketing',
                  description: 'Utilizzati per analizzare le tue azioni e migliorare il sito',
                  linkedCategory: 'marketing'
                }
              ]
            }
          }
        }
      }
    });
  };
  document.head.appendChild(script);

  // Load Google tag when marketing consent is given
  window.loadGoogleTag = function() {
    // cookieconsent 3.x: la categoria accettata si chiede con acceptedCategory()
    // (getCategories() non esiste e per mesi ha impedito al tag di partire).
    var marketingOk = false;
    try { marketingOk = CookieConsent.acceptedCategory('marketing'); } catch (e) {}
    if (marketingOk) {
      // Only load gtag if not already loaded
      if (!window.gtag) {
        const gtag_script = document.createElement('script');
        gtag_script.async = true;
        gtag_script.src = 'https://www.googletagmanager.com/gtag/js?id=AW-969285863';
        document.head.appendChild(gtag_script);

        window.dataLayer = window.dataLayer || [];
        function gtag() { dataLayer.push(arguments); }
        window.gtag = gtag;
        gtag('js', new Date());
        gtag('config', 'AW-969285863', {
          'anonymize_ip': true
        });
      }
    }
  };
})();
