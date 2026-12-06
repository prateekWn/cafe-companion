// The Café Companion — Client-side Application Logic

let currentLanguage = 'en';
let currentSession = null;
let activeMatchId = null;
let currentPendingInvite = null;
let pollInterval = null;

const I18N = {
  en: {
    menu: 'PlainMenu',
    lounge: 'Café Lounge',
    title: 'Zero Pretentious Jargon',
    desc: 'We removed the fancy barista words so you know exactly how it tastes and what ingredients are inside.',
    searchPlaceholder: 'Search or type any confusing menu word...',
    askGemini: '✨ Ask Gemini',
    howItTastes: '👅 How it Tastes:',
    realIngredients: '🥣 Real Ingredients Used:',
    allergens: '⚠️ Allergens:',
    caffeine: '⚡ Caffeine:',
    sweet: 'Sweet',
    bitter: 'Bitter',
    acidity: 'Acidity',
    cream: 'Cream',
    anonymous: 'Anonymous',
    noPersonalInfo: 'Zero personal info is shared',
    reroll: 'Reroll 🎲',
    vibeLabel: 'My Current Vibe Today:',
    vibes: {
      'Coding & Tech': '💻 Coding & Tech',
      'Reading a Book': '📚 Reading a Book',
      'Casual Chat': '☕ Casual Chat',
      'Silent Cowork': '🤫 Silent Cowork'
    },
    shieldTitle: 'Double Opt-In Shield Active',
    shieldDesc: 'You can only connect or message if <strong>both</strong> you and the other person give mutual consent.',
    patronsHeading: 'Patrons Here Right Now',
    activeSuffix: 'active',
    noPatrons: 'No other patrons checked into lounge yet.',
    minAgo: 'm ago',
    waveBtn: 'Wave 👋',
    waveSent: 'Wave sent to {alias}! If they consent to connect, your conversation room will open.',
    customTitle: '✨ Demystify Any Menu Item',
    customDesc: 'Paste or type any confusing barista description to get the plain taste & ingredients:',
    customSubmit: 'Explain in Plain Words',
    consentTitle: 'Connection Request',
    consentSubtitle: 'A fellow patron wants to connect with you.',
    consentAliasLabel: 'Patron Alias:',
    consentVibeLabel: 'Their Vibe:',
    consentPrivacyNote: 'Zero contact details or personal identity will ever be revealed.',
    consentDecline: 'Decline Silently',
    consentAccept: 'Consent to Connect ✓',
    connectedTitle: 'Mutual Match Connected!',
    connectedSubtitle: 'Both of you gave consent to connect.',
    icebreakerLabel: '💡 Gemini Icebreaker:',
    chatPlaceholder: 'Send anonymous message...',
    chatSend: 'Send',
    chatClose: 'Close / End Chat'
  },
  hi: {
    menu: 'सरल मेनू',
    lounge: 'कैफ़े लाउंज',
    title: 'कठिन शब्दों से मुक्ति',
    desc: 'हमने भारी-भरकम शब्द हटा दिए हैं ताकि आप स्वाद और सामग्री आसानी से समझ सकें।',
    searchPlaceholder: 'कोई भी कठिन मेनू शब्द खोजें या लिखें...',
    askGemini: '✨ Gemini से पूछें',
    howItTastes: '👅 स्वाद कैसा है:',
    realIngredients: '🥣 असली सामग्री:',
    allergens: '⚠️ एलर्जेन:',
    caffeine: '⚡ कैफ़ीन:',
    sweet: 'मीठा',
    bitter: 'कड़वा',
    acidity: 'खट्टापन',
    cream: 'क्रीमी',
    anonymous: 'गुमनाम',
    noPersonalInfo: 'कोई भी निजी जानकारी साझा नहीं की जाती',
    reroll: 'नया नाम 🎲',
    vibeLabel: 'आज मेरा मूड / वाइब:',
    vibes: {
      'Coding & Tech': '💻 कोडिंग और टेक',
      'Reading a Book': '📚 किताब पढ़ना',
      'Casual Chat': '☕ हल्की बातचीत',
      'Silent Cowork': '🤫 शांत सह-कार्य'
    },
    shieldTitle: 'डबल ऑप्ट-इन सुरक्षा सक्रिय',
    shieldDesc: 'आप तभी जुड़ या बात कर सकते हैं जब <strong>दोनों</strong> पक्ष आपसी सहमति दें।',
    patronsHeading: 'अभी कैफ़े में मौजूद लोग',
    activeSuffix: 'सक्रिय',
    noPatrons: 'अभी लाउंज में कोई और मौजूद नहीं है।',
    minAgo: 'मि. पहले',
    waveBtn: 'हाय भेजें 👋',
    waveSent: '{alias} को अनुरोध भेजा गया! यदि वे सहमति देते हैं, तो चैट रूम खुल जाएगा।',
    customTitle: '✨ किसी भी मेनू आइटम को समझें',
    customDesc: 'सरल स्वाद और सामग्री जानने के लिए कोई भी कठिन नाम या विवरण लिखें:',
    customSubmit: 'सरल शब्दों में समझाएं',
    consentTitle: 'कनेक्शन अनुरोध',
    consentSubtitle: 'एक साथी ग्राहक आपसे जुड़ना चाहता है।',
    consentAliasLabel: 'ग्राहक का उपनाम:',
    consentVibeLabel: 'उनकी वाइब:',
    consentPrivacyNote: 'कोई भी संपर्क विवरण या निजी पहचान कभी साझा नहीं की जाएगी।',
    consentDecline: 'चुपचाप अस्वीकार करें',
    consentAccept: 'जुड़ने की सहमति दें ✓',
    connectedTitle: 'आपसी सहमति से जुड़ गए!',
    connectedSubtitle: 'आप दोनों ने जुड़ने की सहमति दे दी है।',
    icebreakerLabel: '💡 Gemini बातचीत की शुरुआत:',
    chatPlaceholder: 'गुमनाम संदेश भेजें...',
    chatSend: 'भेजें',
    chatClose: 'बंद करें / चैट समाप्त करें'
  },
  es: {
    menu: 'Menú Simple',
    lounge: 'Salón del Café',
    title: 'Sin Palabras Raras',
    desc: 'Eliminamos los términos pretenciosos para que conozcas el sabor y los ingredientes reales.',
    searchPlaceholder: 'Busca o escribe cualquier término confuso...',
    askGemini: '✨ Preguntar a Gemini',
    howItTastes: '👅 Cómo Sabe:',
    realIngredients: '🥣 Ingredientes Reales:',
    allergens: '⚠️ Alérgenos:',
    caffeine: '⚡ Cafeína:',
    sweet: 'Dulce',
    bitter: 'Amargo',
    acidity: 'Acidez',
    cream: 'Cremosidad',
    anonymous: 'Anónimo',
    noPersonalInfo: 'Nunca se comparte información personal',
    reroll: 'Cambiar 🎲',
    vibeLabel: 'Mi Vibra de Hoy:',
    vibes: {
      'Coding & Tech': '💻 Programación y Tech',
      'Reading a Book': '📚 Leyendo un Libro',
      'Casual Chat': '☕ Charla Casual',
      'Silent Cowork': '🤫 Trabajo en Silencio'
    },
    shieldTitle: 'Escudo de Doble Consentimiento',
    shieldDesc: 'Solo pueden conectar o chatear si <strong>ambos</strong> dan su consentimiento mutuo.',
    patronsHeading: 'Personas Aquí Ahora',
    activeSuffix: 'activos',
    noPatrons: 'Aún no hay otras personas en el salón.',
    minAgo: 'min',
    waveBtn: 'Saludar 👋',
    waveSent: '¡Saludo enviado a {alias}! Si acepta conectar, se abrirá el chat.',
    customTitle: '✨ Descifra Cualquier Producto',
    customDesc: 'Escribe cualquier descripción confusa para ver el sabor y los ingredientes reales:',
    customSubmit: 'Explicar en Palabras Simples',
    consentTitle: 'Solicitud de Conexión',
    consentSubtitle: 'Otro cliente anónimo quiere conectar contigo.',
    consentAliasLabel: 'Alias:',
    consentVibeLabel: 'Su Vibra:',
    consentPrivacyNote: 'Nunca se revelarán datos de contacto ni identidad personal.',
    consentDecline: 'Rechazar en Silencio',
    consentAccept: 'Aceptar Conexión ✓',
    connectedTitle: '¡Conexión Mutua Confirmada!',
    connectedSubtitle: 'Ambos dieron su consentimiento para conectar.',
    icebreakerLabel: '💡 Rompehielos de Gemini:',
    chatPlaceholder: 'Enviar mensaje anónimo...',
    chatSend: 'Enviar',
    chatClose: 'Cerrar / Terminar Chat'
  },
  fr: {
    menu: 'Menu Simple',
    lounge: 'Salon Café',
    title: 'Zéro Jargon Inutile',
    desc: 'Nous avons retiré les termes complexes pour vous expliquer le goût réel et les ingrédients.',
    searchPlaceholder: 'Rechercher un terme de menu complexe...',
    askGemini: '✨ Demander à Gemini',
    howItTastes: '👅 Quel Goût Ça A :',
    realIngredients: '🥣 Vrais Ingrédients :',
    allergens: '⚠️ Allergènes :',
    caffeine: '⚡ Caféine :',
    sweet: 'Sucré',
    bitter: 'Amer',
    acidity: 'Acidité',
    cream: 'Onctueux',
    anonymous: 'Anonyme',
    noPersonalInfo: 'Aucune donnée personnelle partagée',
    reroll: 'Changer 🎲',
    vibeLabel: 'Mon Ambiance du Jour :',
    vibes: {
      'Coding & Tech': '💻 Code & Tech',
      'Reading a Book': '📚 Lecture',
      'Casual Chat': '☕ Discussion Détente',
      'Silent Cowork': '🤫 Travail Silencieux'
    },
    shieldTitle: 'Bouclier Double Consentement',
    shieldDesc: 'Vous ne pouvez vous connecter que si <strong>vous deux</strong> donnez votre accord mutuel.',
    patronsHeading: 'Personnes Présentes Ici',
    activeSuffix: 'actifs',
    noPatrons: 'Personne d’autre dans le salon pour le moment.',
    minAgo: 'min',
    waveBtn: 'Saluer 👋',
    waveSent: 'Signe envoyé à {alias} ! S’il accepte, le salon de discussion s’ouvrira.',
    customTitle: '✨ Décrypter un Article',
    customDesc: 'Saisissez une description complexe pour connaître le vrai goût et les ingrédients :',
    customSubmit: 'Expliquer Simplement',
    consentTitle: 'Demande de Connexion',
    consentSubtitle: 'Un client anonyme souhaite se connecter avec vous.',
    consentAliasLabel: 'Pseudonyme :',
    consentVibeLabel: 'Son Ambiance :',
    consentPrivacyNote: 'Aucune coordonnée ou identité personnelle ne sera révélée.',
    consentDecline: 'Refuser Discrètement',
    consentAccept: 'Accepter ✓',
    connectedTitle: 'Connexion Mutuelle Établie !',
    connectedSubtitle: 'Vous avez tous deux consenti à vous connecter.',
    icebreakerLabel: '💡 Brise-glace Gemini :',
    chatPlaceholder: 'Envoyer un message anonyme...',
    chatSend: 'Envoyer',
    chatClose: 'Fermer / Terminer'
  }
};

function t() {
  return I18N[currentLanguage] || I18N.en;
}

// Initialization
document.addEventListener('DOMContentLoaded', async () => {
  const params = new URLSearchParams(window.location.search);
  const langParam = params.get('lang');
  if (langParam && I18N[langParam]) {
    currentLanguage = langParam;
    document.getElementById('langSelect').value = langParam;
    applyTranslations();
  }

  await initSession();
  await loadMenu();

  if (params.get('tab') === 'lounge') {
    showTab('lounge');
  }
  startPolling();
});

// Session Setup
async function initSession() {
  const savedSession = localStorage.getItem('cafe_session');
  if (savedSession) {
    try {
      currentSession = JSON.parse(savedSession);
      updateSessionUI();
      return;
    } catch (e) {
      localStorage.removeItem('cafe_session');
    }
  }

  // Create new session via API
  try {
    const res = await fetch('/api/lounge/join', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ preferred_vibe: 'Coding & Tech', table_number: 'Table 4' })
    });
    const data = await res.json();
    currentSession = data.session;
    localStorage.setItem('cafe_session', JSON.stringify(currentSession));
    updateSessionUI();
  } catch (err) {
    console.error('Failed to init anonymous session:', err);
  }
}

function updateSessionUI() {
  if (!currentSession) return;
  document.getElementById('myAlias').innerText = currentSession.alias;
  document.getElementById('myAvatar').innerText = currentSession.avatar_icon;
  setVibeButtonState(currentSession.vibe);
}

async function rerollPersona() {
  localStorage.removeItem('cafe_session');
  await initSession();
  await loadPatrons();
}

// Tab Switching
function showTab(tab) {
  const menuEl = document.getElementById('tabMenu');
  const loungeEl = document.getElementById('tabLounge');
  const menuBtn = document.getElementById('tabMenuBtn');
  const loungeBtn = document.getElementById('tabLoungeBtn');

  if (tab === 'menu') {
    menuEl.classList.remove('hidden');
    loungeEl.classList.add('hidden');
    menuBtn.className = "py-2.5 rounded-xl transition-all shadow-sm bg-white text-[#2C1810] flex items-center justify-center gap-2 font-semibold";
    loungeBtn.className = "py-2.5 rounded-xl transition-all text-[#6F4E37] hover:text-[#2C1810] flex items-center justify-center gap-2 font-medium";
  } else {
    loungeEl.classList.remove('hidden');
    menuEl.classList.add('hidden');
    loungeBtn.className = "py-2.5 rounded-xl transition-all shadow-sm bg-white text-[#2C1810] flex items-center justify-center gap-2 font-semibold";
    menuBtn.className = "py-2.5 rounded-xl transition-all text-[#6F4E37] hover:text-[#2C1810] flex items-center justify-center gap-2 font-medium";
    loadPatrons();
  }
}

// PlainMenu: Fetch and Render Menu Items
async function loadMenu() {
  const container = document.getElementById('menuItemsContainer');
  const query = document.getElementById('menuSearch').value.trim();
  const url = `/api/menu?lang=${encodeURIComponent(currentLanguage)}` + (query ? `&q=${encodeURIComponent(query)}` : '');

  try {
    const res = await fetch(url);
    const data = await res.json();
    renderMenuItems(data.items);
  } catch (err) {
    container.innerHTML = `<div class="text-xs text-red-500 text-center py-4">Failed to load menu items.</div>`;
  }
}

function renderMenuItems(items) {
  const container = document.getElementById('menuItemsContainer');
  container.innerHTML = '';

  if (!items || items.length === 0) {
    container.innerHTML = `<div class="text-xs text-gray-500 text-center py-6">No matching menu items found.</div>`;
    return;
  }

  items.forEach(item => {
    const card = document.createElement('div');
    card.className = "bg-[#FAF5EE] rounded-2xl p-4 border border-[#EADDCD] space-y-3 transition hover:border-[#C4A482]";
    card.innerHTML = `
      <div>
        <div class="flex items-start justify-between gap-2">
          <span class="text-[11px] text-gray-400 line-through block italic">${escapeHtml(item.fancy_name)}</span>
          <span class="text-xs font-bold text-[#6F4E37] bg-[#F5EDE3] px-2 py-0.5 rounded-full">${escapeHtml(item.price)}</span>
        </div>
        <h4 class="text-sm font-bold text-[#2C1810] mt-0.5">${escapeHtml(item.plain_title)}</h4>
      </div>

      <div class="bg-white/80 p-2.5 rounded-xl border border-[#F0E4D4] space-y-2 text-xs">
        <div>
          <span class="font-semibold text-[#6F4E37] text-[11px] block">${t().howItTastes}</span>
          <p class="text-gray-700 text-xs mt-0.5 leading-snug">${escapeHtml(item.taste_summary)}</p>
        </div>
        
        <div class="pt-1 border-t border-[#F5EDE3]">
          <span class="font-semibold text-[#6F4E37] text-[11px] block">${t().realIngredients}</span>
          <ul class="list-disc list-inside text-gray-600 text-[11px] mt-0.5 space-y-0.5">
            ${item.ingredients.map(ing => `<li>${escapeHtml(ing)}</li>`).join('')}
          </ul>
        </div>

        <div class="pt-1 flex items-center justify-between text-[10px] text-gray-500">
          <span>${t().allergens} ${escapeHtml(item.allergens.join(', '))}</span>
          <span class="font-semibold text-[#6F4E37]">${t().caffeine} ${escapeHtml(item.caffeine_level)}</span>
        </div>
      </div>

      <!-- Taste Meters -->
      <div class="grid grid-cols-4 gap-1 text-[10px] text-center font-medium text-[#6F4E37]">
        <div class="bg-[#F5EDE3] py-1 rounded-lg">${t().sweet}: ${item.meters.sweetness}%</div>
        <div class="bg-[#F5EDE3] py-1 rounded-lg">${t().bitter}: ${item.meters.bitterness}%</div>
        <div class="bg-[#F5EDE3] py-1 rounded-lg">${t().acidity}: ${item.meters.acidity}%</div>
        <div class="bg-[#F5EDE3] py-1 rounded-lg">${t().cream}: ${item.meters.creaminess || 0}%</div>
      </div>
    `;
    container.appendChild(card);
  });
}

// Search and Language Change
let searchTimeout = null;
function onSearchInput() {
  clearTimeout(searchTimeout);
  searchTimeout = setTimeout(() => {
    loadMenu();
  }, 300);
}

function onLanguageChange() {
  currentLanguage = document.getElementById('langSelect').value;
  applyTranslations();
  loadMenu();
  loadPatrons();
}

function applyTranslations() {
  const tr = t();
  document.getElementById('tabMenuLabel').innerText = tr.menu;
  document.getElementById('tabLoungeLabel').innerText = tr.lounge;
  document.getElementById('jargonTitle').innerText = tr.title;
  document.getElementById('jargonDesc').innerText = tr.desc;
  document.getElementById('menuSearch').placeholder = tr.searchPlaceholder;
  document.getElementById('askGeminiBtn').innerText = tr.askGemini;

  // Lounge UI
  document.getElementById('anonymousBadge').innerText = tr.anonymous;
  document.getElementById('noPersonalInfo').innerText = tr.noPersonalInfo;
  document.getElementById('rerollBtn').innerText = tr.reroll;
  document.getElementById('vibeLabel').innerText = tr.vibeLabel;
  document.querySelectorAll('#vibeSelector button').forEach(btn => {
    const vibeKey = btn.getAttribute('data-vibe');
    if (vibeKey && tr.vibes[vibeKey]) {
      btn.innerText = tr.vibes[vibeKey];
    }
  });
  document.getElementById('shieldTitle').innerText = tr.shieldTitle;
  document.getElementById('shieldDesc').innerHTML = tr.shieldDesc;
  document.getElementById('patronsHeading').innerText = tr.patronsHeading;

  // Modals
  document.getElementById('customDecodeTitle').innerText = tr.customTitle;
  document.getElementById('customDecodeDesc').innerText = tr.customDesc;
  document.getElementById('btnDecodeSubmit').innerText = tr.customSubmit;
  document.getElementById('consentTitle').innerText = tr.consentTitle;
  document.getElementById('consentSubtitle').innerText = tr.consentSubtitle;
  document.getElementById('consentAliasLabel').innerText = tr.consentAliasLabel;
  document.getElementById('consentVibeLabel').innerText = tr.consentVibeLabel;
  document.getElementById('consentPrivacyNote').innerText = tr.consentPrivacyNote;
  document.getElementById('consentDeclineBtn').innerText = tr.consentDecline;
  document.getElementById('consentAcceptBtn').innerText = tr.consentAccept;
  document.getElementById('connectedTitle').innerText = tr.connectedTitle;
  document.getElementById('connectedSubtitle').innerText = tr.connectedSubtitle;
  document.getElementById('icebreakerLabel').innerText = tr.icebreakerLabel;
  document.getElementById('chatInput').placeholder = tr.chatPlaceholder;
  document.getElementById('chatSendBtn').innerText = tr.chatSend;
  document.getElementById('chatCloseBtn').innerText = tr.chatClose;
}

// Custom Gemini Jargon Decoder
function openCustomDecodeModal() {
  document.getElementById('customDecodeModal').classList.remove('hidden');
  document.getElementById('customDecodeResult').classList.add('hidden');
}

function closeCustomDecodeModal() {
  document.getElementById('customDecodeModal').classList.add('hidden');
}

async function submitCustomDecode() {
  const name = document.getElementById('customItemName').value.trim();
  const desc = document.getElementById('customItemDesc').value.trim();
  if (!name) return;

  const btn = document.getElementById('btnDecodeSubmit');
  btn.innerText = 'Decoding with Gemini...';
  btn.disabled = true;

  try {
    const res = await fetch('/api/menu/decode', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ fancy_name: name, raw_description: desc, target_language: currentLanguage })
    });
    const data = await res.json();
    const d = data.decoded;

    document.getElementById('customResultTitle').innerText = d.plain_title;
    document.getElementById('customResultTaste').innerText = d.taste_summary;
    document.getElementById('customResultIngredients').innerHTML = `<strong>Ingredients:</strong> ${d.ingredients.join(', ')}<br><strong>Allergens:</strong> ${d.allergens.join(', ')}`;
    document.getElementById('customDecodeResult').classList.remove('hidden');
  } catch (err) {
    alert('Failed to decode item: ' + err);
  } finally {
    btn.innerText = t().customSubmit;
    btn.disabled = false;
  }
}

// Lounge: Active Patrons & Vibe Selection
async function loadPatrons() {
  if (!currentSession) return;
  const container = document.getElementById('patronsList');
  try {
    const res = await fetch(`/api/lounge/vibes?session_id=${encodeURIComponent(currentSession.session_id)}`);
    const data = await res.json();
    const patrons = data.patrons || [];

    document.getElementById('patronCountBadge').innerText = `${patrons.length} ${t().activeSuffix}`;
    container.innerHTML = '';

    if (patrons.length === 0) {
      container.innerHTML = `<div class="text-xs text-gray-500 text-center py-6">${t().noPatrons}</div>`;
      return;
    }

    patrons.forEach(p => {
      const localizedVibe = t().vibes[p.vibe] || p.vibe;
      const card = document.createElement('div');
      card.className = "bg-white p-3 rounded-2xl border border-[#EADDCD] flex items-center justify-between shadow-2xs";
      card.innerHTML = `
        <div class="flex items-center gap-2.5">
          <div class="w-9 h-9 rounded-full bg-[#FAF5EE] border border-[#E0D0C0] flex items-center justify-center text-sm">${p.avatar_icon}</div>
          <div>
            <div class="flex items-center gap-1.5">
              <span class="text-xs font-bold text-[#2C1810]">${escapeHtml(p.alias)}</span>
              <span class="text-[10px] text-gray-400">• ${p.active_since_minutes}${t().minAgo}</span>
            </div>
            <span class="text-[11px] text-[#6F4E37] font-medium">${escapeHtml(localizedVibe)}</span>
          </div>
        </div>
        <button onclick="sendWave('${p.session_id}', '${escapeHtml(p.alias)}')" 
                class="bg-[#FAF5EE] hover:bg-[#6F4E37] hover:text-white text-[#6F4E37] text-xs font-semibold px-3 py-1.5 rounded-xl border border-[#C4A482] transition">
          ${t().waveBtn}
        </button>
      `;
      container.appendChild(card);
    });
  } catch (err) {
    console.error('Failed to load patrons:', err);
  }
}

async function setMyVibe(vibe) {
  if (!currentSession) return;
  currentSession.vibe = vibe;
  setVibeButtonState(vibe);
  try {
    await fetch(`/api/lounge/vibe/update?session_id=${encodeURIComponent(currentSession.session_id)}&vibe=${encodeURIComponent(vibe)}`, { method: 'POST' });
  } catch (e) {
    console.error('Failed to update vibe:', e);
  }
}

function setVibeButtonState(vibe) {
  document.querySelectorAll('#vibeSelector button').forEach(btn => {
    const vibeKey = btn.getAttribute('data-vibe');
    if (vibeKey === vibe || btn.innerText.includes(vibe)) {
      btn.className = "vibe-btn active p-2 rounded-xl border border-[#6F4E37] bg-[#6F4E37] text-white font-medium text-left text-xs";
    } else {
      btn.className = "vibe-btn p-2 rounded-xl border border-[#E0D0C0] bg-white text-[#2C1810] text-left text-xs";
    }
  });
}

// Double Opt-In Flow: Wave & Consent
async function sendWave(targetSessionId, targetAlias) {
  if (!currentSession) return;
  try {
    const res = await fetch('/api/match/request', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ from_session_id: currentSession.session_id, target_session_id: targetSessionId })
    });
    const data = await res.json();
    activeMatchId = data.match.match_id;
    alert(t().waveSent.replace('{alias}', targetAlias));
  } catch (err) {
    alert('Wave error: ' + err);
  }
}

// Polling for incoming invites and match status
function startPolling() {
  if (pollInterval) clearInterval(pollInterval);
  pollInterval = setInterval(async () => {
    if (!currentSession) return;

    // 1. Check for incoming connection requests
    try {
      const res = await fetch(`/api/match/pending?session_id=${encodeURIComponent(currentSession.session_id)}`);
      const data = await res.json();
      const pending = data.pending_matches || [];
      if (pending.length > 0 && !currentPendingInvite) {
        currentPendingInvite = pending[0];
        document.getElementById('modalAlias').innerText = currentPendingInvite.initiator_alias;
        document.getElementById('modalVibe').innerText = t().vibes[currentPendingInvite.initiator_vibe] || currentPendingInvite.initiator_vibe;
        document.getElementById('consentModal').classList.remove('hidden');
      }
    } catch (e) {}

    // 2. Check if active requested match has been accepted
    if (activeMatchId) {
      try {
        const mRes = await fetch(`/api/match/${encodeURIComponent(activeMatchId)}/status`);
        const mData = await mRes.json();
        if (mData.match.status === 'CONNECTED' && document.getElementById('connectedModal').classList.contains('hidden')) {
          openConnectedChat(mData.match);
        }
      } catch (e) {}
    }

    // 3. Poll chat messages if chat modal is open
    if (activeMatchId && !document.getElementById('connectedModal').classList.contains('hidden')) {
      pollChatMessages();
    }
  }, 3000);
}

async function handleConsentResponse(consented) {
  document.getElementById('consentModal').classList.add('hidden');
  if (!currentPendingInvite) return;

  const matchId = currentPendingInvite.match_id;
  currentPendingInvite = null;

  try {
    const res = await fetch('/api/match/consent', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        match_id: matchId,
        session_id: currentSession.session_id,
        consented: consented
      })
    });
    const data = await res.json();
    if (consented && data.match.status === 'CONNECTED') {
      activeMatchId = data.match.match_id;
      openConnectedChat(data.match);
    }
  } catch (err) {
    console.error('Consent error:', err);
  }
}

function openConnectedChat(match) {
  document.getElementById('icebreakerText').innerText = match.icebreaker || "Ask about what they're enjoying at the café today!";
  document.getElementById('connectedModal').classList.remove('hidden');
  pollChatMessages();
}

async function pollChatMessages() {
  if (!activeMatchId || !currentSession) return;
  try {
    const res = await fetch(`/api/chat/${encodeURIComponent(activeMatchId)}/messages?session_id=${encodeURIComponent(currentSession.session_id)}`);
    const data = await res.json();
    const box = document.getElementById('chatBox');
    box.innerHTML = '';
    (data.messages || []).forEach(msg => {
      const isMe = msg.sender_alias === currentSession.alias;
      const el = document.createElement('div');
      el.className = isMe 
        ? "bg-[#6F4E37] text-white p-2 rounded-xl shadow-2xs max-w-[85%] ml-auto text-xs"
        : "bg-white p-2 rounded-xl shadow-2xs max-w-[85%] border text-gray-700 text-xs";
      el.innerHTML = `<span class="font-bold block text-[10px] ${isMe ? 'text-amber-200' : 'text-[#6F4E37]'}">${escapeHtml(msg.sender_alias)}</span>${escapeHtml(msg.text)}`;
      box.appendChild(el);
    });
    box.scrollTop = box.scrollHeight;
  } catch (e) {}
}

async function sendChatMessage() {
  const input = document.getElementById('chatInput');
  const text = input.value.trim();
  if (!text || !activeMatchId || !currentSession) return;

  try {
    await fetch(`/api/chat/${encodeURIComponent(activeMatchId)}/send`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ session_id: currentSession.session_id, text: text })
    });
    input.value = '';
    pollChatMessages();
  } catch (err) {
    alert('Failed to send message: ' + err);
  }
}

function closeConnectedModal() {
  document.getElementById('connectedModal').classList.add('hidden');
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}
