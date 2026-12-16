// Optional Face ID / Touch ID lock using the device's passkey prompt (WebAuthn).
// It keeps the screen covered until you unlock; locks on open and after a minute in the background.
(function (HSA) {
  'use strict';

  const KEY = 'lockCredentialID';
  const RELOCK_AFTER = 60_000;
  const b64 = buf => btoa(String.fromCharCode(...new Uint8Array(buf)));
  const unb64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const random = n => crypto.getRandomValues(new Uint8Array(n));

  const lock = {
    get enabled() { return !!localStorage.getItem(KEY); },
    isLocked: false,
    error: null,

    /** Whether this device has Face ID / Touch ID for web pages. Some browsers never answer, so give up after 1 s. */
    async supported() {
      if (!(window.PublicKeyCredential && PublicKeyCredential.isUserVerifyingPlatformAuthenticatorAvailable)) return false;
      const answer = PublicKeyCredential.isUserVerifyingPlatformAuthenticatorAvailable().catch(() => false);
      return !!(await Promise.race([answer, new Promise(r => setTimeout(() => r(false), 1000))]));
    },

    async enable() {
      const cred = await navigator.credentials.create({ publicKey: {
        challenge: random(32),
        rp: { name: 'HSA Receipts', id: location.hostname },
        user: { id: random(16), name: 'HSA Receipts lock', displayName: 'HSA Receipts lock' },
        pubKeyCredParams: [{ type: 'public-key', alg: -7 }, { type: 'public-key', alg: -257 }],
        authenticatorSelection: { authenticatorAttachment: 'platform', userVerification: 'required', residentKey: 'discouraged' },
        timeout: 60_000,
      } });
      localStorage.setItem(KEY, b64(cred.rawId));
    },

    disable() { localStorage.removeItem(KEY); this.isLocked = false; },

    async unlock() {
      try {
        await navigator.credentials.get({ publicKey: {
          challenge: random(32),
          allowCredentials: [{ type: 'public-key', id: unb64(localStorage.getItem(KEY)) }],
          userVerification: 'required',
          timeout: 60_000,
        } });
        this.isLocked = false;
        this.error = null;
      } catch (e) {
        this.error = e.name === 'NotAllowedError' ? null : e.message;
      }
      HSA.emit();
    },

    /** Locks on open unless the page was just reloaded (e.g. coming back from Google sign-in). */
    start() {
      const last = parseInt(sessionStorage.getItem('lastActive') || '0', 10);
      this.isLocked = this.enabled && Date.now() - last > RELOCK_AFTER;
      let hiddenAt = 0;
      const mark = () => sessionStorage.setItem('lastActive', String(this.isLocked ? 0 : Date.now()));
      document.addEventListener('visibilitychange', () => {
        if (document.hidden) { hiddenAt = Date.now(); mark(); }
        else if (this.enabled && hiddenAt && Date.now() - hiddenAt > RELOCK_AFTER) { this.isLocked = true; HSA.emit(); }
      });
      addEventListener('pagehide', mark);
    },
  };

  HSA.lock = lock;
})(globalThis.HSA = globalThis.HSA || {});
