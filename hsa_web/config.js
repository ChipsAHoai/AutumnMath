// Settings for the HSA Receipts web app. This file is public (anyone can load it), so it holds
// no secrets: the Google client ID isn't secret, and the allowed account is stored only as a hash.
window.HSA = window.HSA || {};
HSA.config = {
  // Google Cloud Console > APIs & Services > Credentials > OAuth client ID of type "Web application".
  googleClientId: '679825888608-c8da81k775vljq56u77jumnjvt5e23ol.apps.googleusercontent.com',

  // For "Use a shared folder" (Google's file chooser): an API key from the same project, restricted to the
  // Google Picker API and to the websites https://peaccion.com/*, https://hsa.peaccion.com/* and https://docs.google.com/*.
  pickerApiKey: '',
  projectNumber: '679825888608',

  // SHA-256 of each Google account allowed to sign in (lowercase email). To add one, run:
  //   printf '%s' 'someone@gmail.com' | shasum -a 256
  allowedAccountHashes: ['f9afc2c335dab099038676ed8f93ecf608e078092a17063aee8eb2ace4231540'],

  // Who receipts are for, and who records them.
  patients: ['Hoai', 'Nhi', 'Autumn', 'Molly'],
  recorders: ['Hoai', 'Nhi'],
};
