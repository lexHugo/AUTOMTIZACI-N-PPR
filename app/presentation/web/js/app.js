// =============================================================================
// PPR 1001 - Script Principal Unificado (Monitor de Indicadores & Desglose CIE-10)
// =============================================================================

// Catálogo Oficial de Diagnósticos CIE-10 de Pediatría (MINSA)
const CATALOGO_CIE = {
  "D509": "Anemia por deficiencia de hierro sin especificación (Ferropénica)",
  "D649": "Anemia de tipo no especificado",
  "B680": "Teniasis debida a Taenia solium (cerdo)",
  "B681": "Teniasis debida a Taenia saginata (vaca)",
  "B689": "Teniasis no especificada",
  "B779": "Ascariasis no especificada",
  "B780": "Estrongiloidiasis intestinal",
  "B79": "Tricocefalosis (Trichuris trichiura)",
  "B80": "Oxiuriasis / Enterobiasis",
  "A071": "Giardiasis [lambliasis]",
  "A06": "Amebiasis",
  "B829": "Parasitosis intestinal sin especificación",
  "J00X": "Rinofaringitis aguda [resfriado común]",
  "J040": "Laringitis aguda",
  "J041": "Traqueítis aguda",
  "J042": "Laringotraqueítis aguda",
  "J060": "Faringitis aguda",
  "J068": "Otras infecciones respiratorias agudas",
  "J069": "Infección respiratoria aguda de sitios no especificados",
  "J209": "Bronquitis aguda",
  "J020": "Faringitis estreptocócica",
  "J029": "Faringitis aguda no especificada",
  "J030": "Amigdalitis estreptocócica",
  "J038": "Amigdalitis aguda debida a otros microorganismos",
  "J039": "Amigdalitis aguda no especificada",
  "H650": "Otitis media aguda no supurativa",
  "H651": "Otras otitis medias agudas no supurativas",
  "H660": "Otitis media aguda supurativa",
  "H669": "Otitis media supurativa y no especificada",
  "J010": "Sinusitis maxilar aguda",
  "J011": "Sinusitis frontal aguda",
  "J012": "Sinusitis etmoidal aguda",
  "J013": "Sinusitis esfenoidal aguda",
  "J014": "Pansinusitis aguda",
  "J019": "Sinusitis aguda no especificada",
  "J129": "Neumonía viral no especificada",
  "J159": "Neumonía bacteriana no especificada",
  "J181": "Neumonía lobar no especificada",
  "A369": "Difteria no especificada",
  "A370": "Tos ferina debida a Bordetella pertussis",
  "A371": "Tos ferina debida a Bordetella parapertussis",
  "A378": "Tos ferina debida a otras especies de Bordetella",
  "A379": "Tos ferina no especificada",
  "J120": "Neumonía por adenovirus",
  "J121": "Neumonía por VSR",
  "J122": "Neumonía por virus parainfluenza",
  "J123": "Neumonía por metapneumovirus",
  "J128": "Otras neumonías virales",
  "J13X": "Neumonía debida a Streptococcus pneumoniae",
  "J14X": "Neumonía debida a Haemophilus influenzae",
  "J150": "Neumonía debida a Klebsiella pneumoniae",
  "J151": "Neumonía debida a Pseudomonas",
  "J152": "Neumonía debida a Staphylococcus",
  "J153": "Neumonía debida a Streptococcus del grupo B",
  "J154": "Neumonía debida a otros estreptococos",
  "J157": "Neumonía debida a Mycoplasma pneumoniae",
  "J158": "Otras neumonías bacterianas",
  "J160": "Neumonía por Chlamydia",
  "J168": "Neumonía por otros microorganismos especificados",
  "J050": "Laringitis obstructiva aguda [crup]",
  "J051": "Epiglotitis aguda",
  "J851": "Absceso del pulmón con neumonía",
  "J860": "Piotórax con fístula",
  "J869": "Piotórax sin fístula",
  "J90X": "Derrame pleural no clasificado",
  "J939": "Neumotórax no especificado",
  "J100": "Influenza con neumonía",
  "J110": "Influenza con neumonía (virus no identificado)",
  "J155": "Neumonía debida a Escherichia coli",
  "J156": "Neumonía por otras bacterias gramnegativas",
  "J180": "Bronconeumonía no especificada",
  "J182": "Neumonía hipostática no especificada",
  "J188": "Otras neumonías de microorganismo no especificado",
  "J210": "Bronquiolitis aguda por VSR",
  "J211": "Bronquiolitis aguda por metapneumovirus",
  "J218": "Bronquiolitis aguda por otros microorganismos",
  "J219": "Bronquiolitis aguda no especificada",
  "J440": "Enfermedad pulmonar obstructiva con infección aguda",
  "J441": "Enfermedad pulmonar obstructiva con exacerbación aguda",
  "J448": "Otras enfermedades pulmonares obstructivas crónicas",
  "J449": "Enfermedad pulmonar obstructiva crónica no especificada",
  "J450": "Asma predominantemente alérgica",
  "J451": "Asma no alérgica",
  "J459": "Asma no especificada",
  "J46X": "Estado asmático agudo severo",
  "A009": "Cólera no especificado",
  "A010": "Fiebre tifoidea",
  "A011": "Fiebre paratifoidea A",
  "A012": "Fiebre paratifoidea B",
  "A013": "Fiebre paratifoidea C",
  "A014": "Fiebre paratifoidea no especificada",
  "A020": "Enteritis debida a Salmonella",
  "A040": "Infección debida a Escherichia coli enteropatógena",
  "A041": "Infección debida a Escherichia coli enterotoxígena",
  "A049": "Infección bacteriana intestinal no especificada",
  "A059": "Intoxicación alimentaria bacteriana no especificada",
  "A070": "Balantidiasis",
  "A072": "Criptosporidiosis",
  "A08": "Infecciones intestinales víricas y otras",
  "A082": "Enteritis debida a adenovirus",
  "A083": "Otras enteritis virales",
  "A084": "Infección intestinal viral sin especificación",
  "A090": "Otras gastroenteritis y colitis de origen infeccioso",
  "A099": "Gastroenteritis y colitis de origen no especificado",
  "A030": "Shigelosis debida a Shigella dysenteriae",
  "A039": "Shigelosis de tipo no especificado",
  "A042": "Infección debida a Escherichia coli enteroinvasiva",
  "A043": "Infección debida a Escherichia coli enterohemorrágica",
  "A045": "Enteritis debida a Campylobacter",
  "A060": "Disentería amebiana aguda",
  "A09X": "Diarrea y gastroenteritis de presunto origen infeccioso",
  "E86X": "Depleción del volumen [deshidratación]",
  "R571": "Choque hipovolémico",
  "E872": "Acidosis",
  "K560": "Íleo paralítico"
};

// Catálogo de las 25 Actividades Operativas para la Matriz Mensual
const ACTIVIDADES_PPR = [
  // 1. INMUNIZACIONES (9 AOs)
  {
    codigo: "3325401",
    titulo: "VACUNACIÓN BCG EN RECIEN NACIDOS",
    criterio: "",
    tipo: "CPMS",
    grupo: "inmunizaciones",
    grupoTitulo: "Inmunizaciones & Vacunas (ppr1001_vacunas.py)",
    icon: "fa-syringe",
    color: "sky"
  },
  {
    codigo: "3325402",
    titulo: "VACUNACIÓN HEPATITIS B PEDIÁTRICA (HVB)",
    criterio: "",
    tipo: "CPMS",
    grupo: "inmunizaciones",
    grupoTitulo: "Inmunizaciones & Vacunas (ppr1001_vacunas.py)",
    icon: "fa-syringe",
    color: "sky"
  },
  {
    codigo: "3325403",
    titulo: "VACUNACIÓN PENTAVALENTE (1ra, 2da, 3ra Dosis)",
    criterio: "",
    tipo: "CPMS",
    grupo: "inmunizaciones",
    grupoTitulo: "Inmunizaciones & Vacunas (ppr1001_vacunas.py)",
    icon: "fa-syringe",
    color: "sky"
  },
  {
    codigo: "3325404",
    titulo: "(BCG + HvB)",
    criterio: "",
    tipo: "CPMS",
    grupo: "inmunizaciones",
    grupoTitulo: "Inmunizaciones & Vacunas (ppr1001_vacunas.py)",
    icon: "fa-syringe",
    color: "sky"
  },
  {
    codigo: "3325405",
    titulo: "INFLUENZA PEDIATRICA",
    criterio: "",
    tipo: "CPMS",
    grupo: "inmunizaciones",
    grupoTitulo: "Inmunizaciones & Vacunas (ppr1001_vacunas.py)",
    icon: "fa-syringe",
    color: "sky"
  },
  {
    codigo: "3325406",
    titulo: "INFLUENZA",
    criterio: "",
    tipo: "CPMS",
    grupo: "inmunizaciones",
    grupoTitulo: "Inmunizaciones & Vacunas (ppr1001_vacunas.py)",
    icon: "fa-syringe",
    color: "sky"
  },
  {
    codigo: "3325407",
    titulo: "VACUNACION NINO DE MADRE CON VIH (NEUMOCOCO 3)",
    criterio: "",
    tipo: "CPMS",
    grupo: "inmunizaciones",
    grupoTitulo: "Inmunizaciones & Vacunas (ppr1001_vacunas.py)",
    icon: "fa-syringe",
    color: "sky"
  },
  {
    codigo: "3325408",
    titulo: "ATENCION DE EVENTOS ADVERSOS A VACUNAS",
    criterio: "",
    tipo: "CIE10",
    grupo: "inmunizaciones",
    grupoTitulo: "Inmunizaciones & Vacunas (ppr1001_vacunas.py)",
    icon: "fa-syringe",
    color: "sky"
  },
  {
    codigo: "3325508",
    titulo: "Vacunación Influenza Pediátrica",
    criterio: "",
    tipo: "CIE10",
    grupo: "inmunizaciones",
    grupoTitulo: "Inmunizaciones & Vacunas (ppr1001_vacunas.py)",
    icon: "fa-syringe",
    color: "sky"
  },

  // 2. PEDIATRÍA & MORBILIDAD (16 AOs)
  {
    codigo: "3331501",
    titulo: "Anemia por Deficiencia de Hierro",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-droplet",
    color: "rose"
  },
  {
    codigo: "3341401",
    titulo: "Parasitosis Intestinal en < 5 Años",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-bug",
    color: "amber"
  },
  {
    codigo: "3331101",
    titulo: "IRA No Complicada (Resfrío / Rinofaringitis)",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-head-side-cough",
    color: "teal"
  },
  {
    codigo: "3331102",
    titulo: "FAPA (Faringitis y Amigdalitis Aguda)",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-lungs",
    color: "teal"
  },
  {
    codigo: "3331103",
    titulo: "Otitis Media Aguda (OMA)",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-ear-listen",
    color: "teal"
  },
  {
    codigo: "3331104",
    titulo: "Sinusitis Aguda",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-virus",
    color: "teal"
  },
  {
    codigo: "3331105",
    titulo: "Neumonía No Complicada",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-lungs-virus",
    color: "indigo"
  },
  {
    codigo: "nuemonia",
    titulo: "Neumonía Complicada",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-hospital",
    color: "indigo"
  },
  {
    codigo: "3331301",
    titulo: "Neumonía Muy Grave en < 2 meses",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-circle-exclamation",
    color: "red"
  },
  {
    codigo: "3331305",
    titulo: "Neumonía Muy Grave (2m a 4 años)",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-triangle-exclamation",
    color: "red"
  },
  {
    codigo: "3331502",
    titulo: "SOBA / Asma Bronquial",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-lungs",
    color: "blue"
  },
  {
    codigo: "3331201",
    titulo: "EDA No Complicada (Acuosa Simple)",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-notes-medical",
    color: "amber"
  },
  {
    codigo: "3331203",
    titulo: "EDA Disentérica",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-bacteria",
    color: "amber"
  },
  {
    codigo: "3331204",
    titulo: "EDA Persistente (> 14 días)",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-clock-rotate-left",
    color: "amber"
  },
  {
    codigo: "3331401",
    titulo: "EDA con Algún Grado de Deshidratación",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-faucet-drip",
    color: "rose"
  },
  {
    codigo: "3331305_shock",
    titulo: "EDA con Deshidratación Severa y Shock",
    criterio: "",
    tipo: "CIE-10",
    grupo: "pediatria",
    grupoTitulo: "Pediatría & Morbilidad Infantil (ppr1001_pediatria.py)",
    icon: "fa-heart-pulse",
    color: "red"
  }
];

// Variables de Estado en Memoria
let datosCargados = null;

function detectarGrupoActivo() {
  const path = (window.location.pathname || '').toLowerCase();
  if (path.startsWith('/inmunizaciones')) return 'inmunizaciones';
  if (path.startsWith('/morbilidad')) return 'pediatria';
  const params = new URLSearchParams(window.location.search);
  const g = (params.get('grupo') || '').toLowerCase();
  if (g === 'inmunizaciones' || g === 'pediatria') return g;
  return null;
}

const grupoActivo = detectarGrupoActivo();

// Elementos DOM
const alertBox = document.getElementById('alertBox');

const resultsTopBar = document.getElementById('resultsTopBar');
const resultsSection = document.getElementById('resultsSection');
const persistedBadge = document.getElementById('persistedBadge');
const persistedFileName = document.getElementById('persistedFileName');
const persistedTime = document.getElementById('persistedTime');
const hubCardsGrid = document.getElementById('hubCardsGrid');
const aoDetalleContainer = document.getElementById('aoDetalleContainer');

function detectarCodigoActividad() {
  const match = (window.location.pathname || '').match(/^\/actividad\/([^/?#]+)/i);
  return match ? decodeURIComponent(match[1]).trim() : null;
}

async function cargarDetalleCatalogoAO(ao) {
  const tbody = document.getElementById('aoCatalogoTbody');
  if (!tbody) return;

  try {
    const res = await fetch(`/api/v1/ppr1001/datamart/actividad/${encodeURIComponent(ao.codigo)}/catalogo`);
    if (!res.ok) throw new Error('No se pudo consultar el catálogo de la AO.');
    const payload = await res.json();
    const items = payload.items || [];

    if (items.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="4" class="p-6 text-center text-slate-400">Esta actividad no tiene códigos CPMS/CIE-10 configurados.</td>
        </tr>
      `;
      return;
    }

    tbody.innerHTML = items.map(item => {
      const esCpms = item.tipo_codigo === 'CPMS';
      return `
        <tr class="hover:bg-slate-50 transition">
          <td class="py-3 px-4 font-mono font-bold text-slate-800">${item.codigo_item}</td>
          <td class="py-3 px-3 text-center">
            <span class="px-2 py-0.5 rounded-full text-[10px] font-bold border ${esCpms ? 'bg-sky-50 text-sky-700 border-sky-200' : 'bg-emerald-50 text-emerald-700 border-emerald-200'}">
              ${item.tipo_codigo}
            </span>
          </td>
          <td class="py-3 px-4 ${item.encontrado_en_catalogo ? 'text-slate-800 font-medium' : 'text-slate-400 italic'}">${item.descripcion}</td>
          <td class="py-3 px-4 text-slate-600 text-[11px]">${item.criterio || '-'}</td>
        </tr>
      `;
    }).join('');
  } catch (err) {
    tbody.innerHTML = `
      <tr>
        <td colspan="4" class="p-6 text-center text-rose-500">Error al consultar el catálogo: ${err.message}</td>
      </tr>
    `;
  }
}

function renderizarDetalleAO(data) {
  if (!aoDetalleContainer) return;
  const codigo = detectarCodigoActividad();
  const ao = ACTIVIDADES_PPR.find(a => a.codigo.toLowerCase() === (codigo || '').toLowerCase());

  if (!ao) {
    showAlert(`No se encontró la Actividad Operativa "${codigo || ''}".`, 'error');
    return;
  }

  const esInm = ao.grupo === 'inmunizaciones';
  const navInm = document.getElementById('navInmunizaciones');
  const navMorb = document.getElementById('navMorbilidad');
  const activeNavCls = 'px-3 py-1.5 rounded-xl bg-white text-slate-800 font-bold text-xs shadow-sm flex items-center gap-1.5';
  const inactiveNavCls = 'px-3 py-1.5 rounded-xl bg-white/10 hover:bg-white/20 text-white font-semibold text-xs border border-white/20 transition flex items-center gap-1.5 shadow-xs';
  if (navInm && navMorb) {
    navInm.className = esInm ? activeNavCls : inactiveNavCls;
    navMorb.className = esInm ? inactiveNavCls : activeNavCls;
  }

  const btnVolver = document.getElementById('btnVolverModulo');
  if (btnVolver) {
    btnVolver.href = esInm ? '/inmunizaciones' : '/morbilidad';
    btnVolver.querySelector('span').textContent = esInm ? 'Volver a Inmunizaciones' : 'Volver a Morbilidad';
  }

  const aoBadge = document.getElementById('aoBadgeCodigo');
  aoBadge.textContent = `AO ${ao.codigo.toUpperCase()}`;
  aoBadge.className = esInm
    ? 'font-mono font-bold text-xs px-2.5 py-1 rounded-lg bg-sky-100 text-sky-800 border border-sky-200'
    : 'font-mono font-bold text-xs px-2.5 py-1 rounded-lg bg-emerald-100 text-emerald-800 border border-emerald-200';
  document.getElementById('aoGrupoBadge').textContent = esInm ? 'Inmunizaciones & Vacunas' : 'Morbilidad Infantil & Pediatría';
  document.getElementById('aoTitulo').textContent = ao.titulo;
  const aoCriterioEl = document.getElementById('aoCriterio');
  if (aoCriterioEl) {
    if (ao.criterio) {
      aoCriterioEl.textContent = ao.criterio;
      aoCriterioEl.classList.remove('hidden');
    } else {
      aoCriterioEl.textContent = '';
      aoCriterioEl.classList.add('hidden');
    }
  }

  const totalVal = data ? obtenerValorAO(data, ao.codigo, ao.grupo) : 0;
  document.getElementById('aoTotalAcumulado').textContent = totalVal.toLocaleString('es-PE');

  const thead = document.getElementById('aoMonthlyThead');
  const tbody = document.getElementById('aoMonthlyTbody');
  const meses = (data && data.meses) || [];
  const mensual = (data && data.mensual) || {};
  const mesesFaltantes = new Set((data && data.meses_faltantes) || []);

  if (meses.length === 0) {
    thead.innerHTML = `<tr><th class="py-3 px-4">Actividad</th><th class="py-3 px-4 text-center">Total</th></tr>`;
    tbody.innerHTML = `<tr><td colspan="2" class="p-6 text-center text-slate-400">No hay datos mensuales cargados en el Data Mart.</td></tr>`;
  } else {
    thead.innerHTML = `
      <tr>
        <th class="py-3 px-4 min-w-[220px]">Actividad Operativa</th>
        ${meses.map(m => `
          <th class="py-3 px-3 text-center ${mesesFaltantes.has(m) ? 'bg-amber-50 text-amber-900' : ''}">
            ${formatearNombreMes(m)}
          </th>
        `).join('')}
        <th class="py-3 px-4 text-center bg-emerald-100/70 text-emerald-950 font-extrabold">Total</th>
      </tr>
    `;

    tbody.innerHTML = `
      <tr>
        <td class="py-3.5 px-4 font-semibold text-slate-800">AO ${ao.codigo.toUpperCase()} &bull; ${ao.titulo}</td>
        ${meses.map(m => {
          if (mesesFaltantes.has(m)) {
            return `<td class="py-3.5 px-3 text-center font-mono text-amber-700 bg-amber-50/50">-</td>`;
          }
          const val = obtenerValorAO(mensual[m] || {}, ao.codigo, ao.grupo);
          return `<td class="py-3.5 px-3 text-center font-mono font-bold ${val > 0 ? 'text-emerald-700 bg-emerald-50/50' : 'text-slate-400'}">${val.toLocaleString('es-PE')}</td>`;
        }).join('')}
        <td class="py-3.5 px-4 text-center font-mono font-extrabold text-emerald-900 bg-emerald-50">${totalVal.toLocaleString('es-PE')}</td>
      </tr>
    `;
  }

  cargarDetalleCatalogoAO(ao);
}

function configurarVistaModulo(grupo) {
  if (!grupo) return;
  const esInm = grupo === 'inmunizaciones';

  const navInm = document.getElementById('navInmunizaciones');
  const navMorb = document.getElementById('navMorbilidad');
  const activeNav = esInm ? navInm : navMorb;
  if (activeNav) {
    activeNav.className = 'px-3 py-1.5 rounded-xl bg-white text-slate-800 font-bold text-xs shadow-sm flex items-center gap-1.5';
  }

  const headerTitle = document.getElementById('headerModuleTitle');
  const headerSub = document.getElementById('headerModuleSubtitle');
  const headerIcon = document.getElementById('headerModuleIcon');
  const matrixCardTitle = document.getElementById('matrixCardTitle');
  const matrixCardSubtitle = document.getElementById('matrixCardSubtitle');
  const btnToggleAllCie10 = document.getElementById('btnToggleAllCie10');
  const matrixCieBanner = document.getElementById('matrixCieBanner');

  if (headerTitle) {
    headerTitle.textContent = esInm
      ? 'PPR 1001: Inmunizaciones & Vacunas'
      : 'PPR 1001: Morbilidad Infantil & Pediatría';
  }
  if (headerSub) {
    headerSub.textContent = esInm
      ? 'Monitor de 9 Actividades Operativas de Inmunizaciones'
      : 'Monitor de 16 Actividades Operativas & Desglose CIE-10';
  }
  if (headerIcon) {
    headerIcon.className = esInm
      ? 'fa-solid fa-syringe text-2xl'
      : 'fa-solid fa-stethoscope text-2xl';
  }
  if (matrixCardTitle) {
    matrixCardTitle.textContent = esInm
      ? 'Matriz Comparativa Mensual • Inmunizaciones & Vacunas'
      : 'Matriz Comparativa Mensual • Morbilidad Infantil & Pediatría';
  }
  if (matrixCardSubtitle) {
    matrixCardSubtitle.textContent = esInm
      ? 'Distribución mes a mes de las 9 Actividades Operativas de Inmunizaciones'
      : 'Distribución mes a mes de las 16 Actividades Operativas de Pediatría';
  }
  if (esInm) {
    if (btnToggleAllCie10) btnToggleAllCie10.classList.add('hidden');
    if (matrixCieBanner) matrixCieBanner.classList.add('hidden');
  }
}

function actualizarResumenHub(data) {
  if (!hubCardsGrid || !data) return;
  const sumGrupo = (g) =>
    ACTIVIDADES_PPR
      .filter(ao => ao.grupo === g)
      .reduce((acc, ao) => acc + obtenerValorAO(data, ao.codigo, ao.grupo), 0);

  const mesesCount = (data.meses || []).length;
  const mesesLabel = mesesCount > 0 ? `${mesesCount} ${mesesCount === 1 ? 'mes' : 'meses'}` : 'Sin meses';

  const kpiInm = document.getElementById('kpiInmunizacionesTotal');
  const kpiInmMeses = document.getElementById('kpiInmunizacionesMeses');
  const kpiPed = document.getElementById('kpiPediatriaTotal');
  const kpiPedMeses = document.getElementById('kpiPediatriaMeses');

  if (kpiInm) kpiInm.textContent = sumGrupo('inmunizaciones').toLocaleString('es-PE');
  if (kpiInmMeses) kpiInmMeses.textContent = `(${mesesLabel})`;
  if (kpiPed) kpiPed.textContent = sumGrupo('pediatria').toLocaleString('es-PE');
  if (kpiPedMeses) kpiPedMeses.textContent = `(${mesesLabel})`;
}

function renderizarVistaActiva(data) {
  if (hubCardsGrid) {
    actualizarResumenHub(data);
  }
  if (aoDetalleContainer) {
    renderizarDetalleAO(data);
  }
  if (document.getElementById('matrixTbody')) {
    poblarMatrizMensual(data, grupoActivo);
    if (resultsTopBar) resultsTopBar.classList.remove('hidden');
    if (resultsSection) resultsSection.classList.remove('hidden');
  }
}

// =========================================================================
// 1. INICIALIZACIÓN (DATA MART DIRECTO - SIN LOCALSTORAGE)
// =========================================================================
async function iniciarApp() {
  // Limpiar cualquier residuo previo de LocalStorage o SessionStorage
  limpiarResiduosStorage();
  configurarVistaModulo(grupoActivo);

  // Consultar automáticamente si ya existen datos acumulados en el Data Mart SQLite
  try {
    const response = await fetch('/api/v1/ppr1001/acumulado');
    if (response.ok) {
      const data = await response.json();
      if (data && data.meses && data.meses.length > 0) {
        datosCargados = data;
        if (persistedFileName) persistedFileName.textContent = "Data Mart (SQLite)";
        if (persistedTime) persistedTime.textContent = `(Meses: ${data.meses.length})`;
        if (persistedBadge) persistedBadge.classList.remove('hidden');

        renderizarVistaActiva(data);
        return;
      }
    }
  } catch (e) {
    console.log("Data Mart sin datos previos o esperando carga inicial:", e);
  }

  if (aoDetalleContainer) {
    renderizarDetalleAO({ meses: [], mensual: {} });
  }
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', iniciarApp);
} else {
  iniciarApp();
}

function limpiarResiduosStorage() {
  try {
    localStorage.removeItem('ppr1001_resultado');
    localStorage.removeItem('ppr1001_nombre_archivo');
    localStorage.removeItem('ppr1001_fecha_proceso');
    sessionStorage.removeItem('ultimoResultadoPPR');
    sessionStorage.removeItem('ultimoNombreArchivo');
  } catch (e) {
    // Silencioso
  }
}

// Botón: Consultar Acumulado directamente desde el Data Mart SQLite
const btnConsultarDatamart = document.getElementById('btnConsultarDatamart');
if (btnConsultarDatamart) {
  btnConsultarDatamart.addEventListener('click', async () => {
    btnConsultarDatamart.disabled = true;
    btnConsultarDatamart.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> <span>Consultando Data Mart...</span>';
    hideAlert();
    try {
      const response = await fetch('/api/v1/ppr1001/acumulado');
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Error al consultar acumulado del Data Mart.');
      }
      datosCargados = data;
      if (persistedFileName) persistedFileName.textContent = "Data Mart SQLite (Acumulado)";
      if (persistedTime) persistedTime.textContent = `(Sincronizado: ${new Date().toLocaleTimeString()})`;
      if (persistedBadge) persistedBadge.classList.remove('hidden');
      renderizarVistaActiva(data);
      showAlert('¡Datos acumulados actualizados desde la base de datos Data Mart!', 'success');
    } catch (err) {
      showAlert(err.message, 'error');
    } finally {
      btnConsultarDatamart.disabled = false;
      btnConsultarDatamart.innerHTML = '<i class="fa-solid fa-arrows-rotate text-emerald-300"></i> <span>Actualizar Acumulado</span>';
    }
  });
}


// =========================================================================
// 3. MATRIZ COMPARATIVA MES A MES UNIFICADA CON DESGLOSE CIE-10
// =========================================================================
function formatearNombreMes(mesKey) {
  const nombres = {
    '01': 'Ene', '02': 'Feb', '03': 'Mar', '04': 'Abr',
    '05': 'May', '06': 'Jun', '07': 'Jul', '08': 'Ago',
    '09': 'Set', '10': 'Oct', '11': 'Nov', '12': 'Dic'
  };
  const parts = mesKey.split('-');
  if (parts.length === 2 && nombres[parts[1]]) {
    return `${nombres[parts[1]]} ${parts[0]}`;
  }
  return mesKey;
}

function obtenerValorAO(dataPeriodo, codigo, grupo) {
  if (!dataPeriodo) return 0;
  const sub = dataPeriodo[grupo];
  if (!sub) return 0;
  const prop = `act_operativa_${codigo}`;
  const raw = sub[prop];
  return raw !== undefined ? parseInt(raw, 10) || 0 : 0;
}

function obtenerConteosCieAO(dataPeriodo, codigo) {
  if (!dataPeriodo || !dataPeriodo.pediatria || !dataPeriodo.pediatria.conteos_cie) return {};
  const key = codigo === 'nuemonia' ? 'neumonia' : codigo;
  return dataPeriodo.pediatria.conteos_cie[key] || {};
}

let todosExpandidos = false;

function poblarMatrizMensual(data, grupoFiltro = null) {
  const matrixThead = document.getElementById('matrixThead');
  const matrixTbody = document.getElementById('matrixTbody');
  const monthsCountBadge = document.getElementById('matrixMonthsCountBadge');

  if (!matrixThead || !matrixTbody) return;

  const meses = data.meses || [];
  const mensual = data.mensual || {};
  const mesesFaltantes = new Set(data.meses_faltantes || []);

  // Alerta informativa si existen meses faltantes / huecos en la trama
  const matrixGapAlert = document.getElementById('matrixGapAlert');
  const matrixGapMonthsList = document.getElementById('matrixGapMonthsList');
  if (matrixGapAlert && matrixGapMonthsList) {
    if (mesesFaltantes.size > 0) {
      const nombresFaltantes = Array.from(mesesFaltantes).map(formatearNombreMes).join(', ');
      matrixGapMonthsList.textContent = nombresFaltantes;
      matrixGapAlert.classList.remove('hidden');
    } else {
      matrixGapAlert.classList.add('hidden');
    }
  }

  if (monthsCountBadge) {
    if (mesesFaltantes.size > 0) {
      monthsCountBadge.innerHTML = `<span class="text-emerald-700">${meses.length - mesesFaltantes.size} con datos</span> &bull; <span class="text-amber-700 font-bold">${mesesFaltantes.size} ${mesesFaltantes.size === 1 ? 'pendiente' : 'pendientes'}</span>`;
      monthsCountBadge.classList.remove('bg-emerald-50', 'text-emerald-700', 'border-emerald-200');
      monthsCountBadge.classList.add('bg-amber-50', 'text-amber-800', 'border-amber-200');
    } else {
      monthsCountBadge.textContent = `${meses.length} ${meses.length === 1 ? 'Mes detectado' : 'Meses detectados'}`;
      monthsCountBadge.classList.remove('bg-amber-50', 'text-amber-800', 'border-amber-200');
      monthsCountBadge.classList.add('bg-emerald-50', 'text-emerald-700', 'border-emerald-200');
    }
  }

  // Si no hay desglose mensual en la trama, mostrar mensaje
  if (meses.length === 0) {
    matrixThead.innerHTML = `
      <tr>
        <th class="py-3 px-4">Actividad Operativa</th>
        <th class="py-3 px-4 text-center">Tipo</th>
        <th class="py-3 px-4 text-center">Total Acumulado</th>
      </tr>
    `;
    matrixTbody.innerHTML = `
      <tr>
        <td colspan="3" class="p-8 text-center text-slate-400">
          No se detectaron fechas en el archivo para el desglose mensual.
        </td>
      </tr>
    `;
    return;
  }

  // 1. Construir Encabezados de la Tabla
  let theadHtml = `
    <tr>
      <th class="py-3 px-4 w-80 sm:w-96 sticky left-0 bg-slate-100 z-10 border-r border-slate-200">
        Actividad Operativa &amp; Desglose CIE-10
      </th>
      <th class="py-3 px-3 w-20 text-center border-r border-slate-200">
        Tipo
      </th>
  `;

  meses.forEach(m => {
    const esFaltante = mesesFaltantes.has(m);
    if (esFaltante) {
      theadHtml += `
        <th class="py-2.5 px-3 text-center border-r border-amber-200 bg-amber-50/80 min-w-[95px]" title="Período sin datos en la base de datos (Pendiente de carga)">
          <span class="block font-bold text-amber-900">${formatearNombreMes(m)}</span>
          <span class="inline-flex items-center gap-1 mt-0.5 px-1.5 py-0.5 rounded text-[9px] font-bold bg-amber-200/90 text-amber-900 border border-amber-300">
            <i class="fa-solid fa-clock text-[8px]"></i> Sin datos
          </span>
        </th>
      `;
    } else {
      theadHtml += `
        <th class="py-3 px-3 text-center border-r border-slate-200 min-w-[85px]">
          <span class="block font-bold text-slate-800">${formatearNombreMes(m)}</span>
        </th>
      `;
    }
  });

  theadHtml += `
      <th class="py-3 px-4 text-center bg-emerald-100/70 text-emerald-950 font-extrabold min-w-[110px]">
        Total Acumulado
      </th>
    </tr>
  `;
  matrixThead.innerHTML = theadHtml;

  // 2. Construir Filas de las AOs (filtradas por módulo si aplica) y sus CIE-10 hijos
  let tbodyHtml = '';
  let currentGroup = '';

  const actividadesVisibles = grupoFiltro
    ? ACTIVIDADES_PPR.filter(ao => ao.grupo === grupoFiltro)
    : ACTIVIDADES_PPR;

  actividadesVisibles.forEach(ao => {
    // Si cambia de grupo, agregar fila separadora de categoría interactiva (colapsable)
    if (ao.grupo !== currentGroup) {
      currentGroup = ao.grupo;
      const isVac = currentGroup === 'inmunizaciones';
      tbodyHtml += `
        <tr class="btn-toggle-group cursor-pointer select-none ${isVac ? 'bg-sky-50 hover:bg-sky-100/80 text-sky-900 border-sky-200' : 'bg-emerald-50 hover:bg-emerald-100/80 text-emerald-900 border-emerald-200'} font-bold uppercase tracking-wider text-[11px] border-y transition" data-group="${currentGroup}" title="Clic para colapsar o expandir ${isVac ? 'Inmunizaciones' : 'Pediatría'}">
          <td colspan="${meses.length + 3}" class="py-2.5 px-4">
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-2.5">
                <i class="fa-solid fa-chevron-down text-[10px] transition-transform duration-200" id="chevron-group-${currentGroup}"></i>
                <i class="fa-solid ${isVac ? 'fa-syringe text-sky-600' : 'fa-stethoscope text-emerald-600'}"></i>
                <span>${ao.grupoTitulo}</span>
              </div>
              <div class="flex items-center gap-2 font-normal lowercase tracking-normal text-[11px]">
                <span class="px-2 py-0.5 rounded-full ${isVac ? 'bg-sky-200/70 text-sky-800' : 'bg-emerald-200/70 text-emerald-800'} font-bold">
                  ${isVac ? '9 Actividades' : '16 Actividades'}
                </span>
                <span class="text-slate-400 text-[10px] hidden sm:inline">(clic para colapsar / expandir grupo)</span>
              </div>
            </div>
          </td>
        </tr>
      `;
    }

    const totalVal = obtenerValorAO(data, ao.codigo, ao.grupo);
    const conteosTot = ao.grupo === 'pediatria' ? obtenerConteosCieAO(data, ao.codigo) : {};
    const codigosCieKeys = Object.keys(conteosTot);
    const tieneCie = codigosCieKeys.length > 0;

    // Fila Padre (Actividad Operativa)
    tbodyHtml += `
      <tr id="matrix-row-${ao.codigo}" class="hover:bg-slate-50 transition border-b border-slate-200 matrix-row matrix-parent-row" data-ao="${ao.codigo}" data-grupo="${ao.grupo}" data-search="${ao.codigo.toLowerCase()} ${ao.titulo.toLowerCase()} ${ao.criterio.toLowerCase()}">
        <!-- Nombre AO con toggle acordeón -->
        <td class="py-2.5 px-4 sticky left-0 bg-white border-r border-slate-200 shadow-xs z-1">
          <div class="flex items-center gap-2">
            ${tieneCie ? `
              <button type="button" class="btn-toggle-ao w-6 h-6 rounded hover:bg-slate-100 text-slate-500 hover:text-slate-800 flex items-center justify-center shrink-0 transition" data-ao="${ao.codigo}" title="Mostrar/Ocultar códigos CIE-10">
                <i class="fa-solid fa-chevron-right text-[10px] transition-transform duration-200" id="chevron-${ao.codigo}"></i>
              </button>
            ` : `
              <span class="w-6 h-6 flex items-center justify-center text-slate-300 shrink-0">
                <i class="fa-solid ${ao.grupo === 'inmunizaciones' ? 'fa-syringe text-sky-400' : 'fa-circle-dot'} text-[10px]"></i>
              </span>
            `}
            ${ao.grupo === 'inmunizaciones' ? `
              <a href="/actividad/${ao.codigo}" class="group/link flex items-center gap-2 min-w-0 flex-1 hover:text-sky-700 transition" title="Ver detalle mensual y descripción CPMS">
                <span class="font-mono font-bold text-[10px] px-1.5 py-0.5 rounded shrink-0 bg-sky-100 text-sky-800 group-hover/link:bg-sky-200 transition">
                  AO ${ao.codigo.toUpperCase()}
                </span>
                <div class="min-w-0 flex-1">
                  <span class="font-semibold text-slate-800 group-hover/link:text-sky-700 block truncate text-xs" title="${ao.titulo}">${ao.titulo}</span>
                </div>
                <span class="text-[10px] font-semibold text-sky-600 bg-sky-50 border border-sky-200 px-2 py-0.5 rounded shrink-0 group-hover/link:bg-sky-100 transition">
                  Ver CPMS &rarr;
                </span>
              </a>
            ` : `
              <a href="/actividad/${ao.codigo}" class="group/link flex items-center gap-2 min-w-0 flex-1 hover:text-emerald-700 transition" title="Ver detalle mensual y descripción CIE-10">
                <span class="font-mono font-bold text-[10px] px-1.5 py-0.5 rounded shrink-0 bg-emerald-100 text-emerald-800 group-hover/link:bg-emerald-200 transition">
                  AO ${ao.codigo.toUpperCase()}
                </span>
                <div class="min-w-0 flex-1">
                  <span class="font-semibold text-slate-800 group-hover/link:text-emerald-700 block truncate text-xs" title="${ao.titulo}">${ao.titulo}</span>
                </div>
                <span class="text-[10px] font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded shrink-0 group-hover/link:bg-emerald-100 transition">
                  Ver CIE-10 &rarr;
                </span>
              </a>
            `}
            ${tieneCie ? `
              <span class="text-[10px] text-slate-500 bg-slate-100 font-medium px-1.5 py-0.5 rounded border border-slate-200 shrink-0">
                ${codigosCieKeys.length} CIE-10
              </span>
            ` : ''}
          </div>
        </td>

        <!-- Tipo / Criterio -->
        <td class="py-2.5 px-3 text-center border-r border-slate-200 font-mono text-[10px] font-semibold text-slate-500">
          ${ao.tipo}
        </td>
    `;

    // Celdas por Mes (AO)
    meses.forEach(m => {
      const esFaltante = mesesFaltantes.has(m);
      if (esFaltante) {
        tbodyHtml += `
          <td class="py-2.5 px-3 text-center border-r border-amber-100 bg-amber-50/25 font-mono text-slate-400 select-none" title="Mes ${formatearNombreMes(m)}: Sin datos registrados">
            <span class="inline-block px-1.5 py-0.5 rounded bg-slate-100 text-slate-400 text-xs font-semibold">-</span>
          </td>
        `;
      } else {
        const dataMes = mensual[m];
        const valMes = obtenerValorAO(dataMes, ao.codigo, ao.grupo);
        tbodyHtml += `
          <td class="py-2.5 px-3 text-center border-r border-slate-200 font-mono ${valMes > 0 ? 'font-bold text-slate-900 bg-emerald-50/40' : 'text-slate-300'}">
            ${valMes > 0 ? `<span class="inline-block px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800 font-bold text-xs">${valMes}</span>` : '0'}
          </td>
        `;
      }
    });

    // Celda Total Acumulado (AO)
    tbodyHtml += `
        <td class="py-2.5 px-4 text-center font-mono font-extrabold bg-slate-50/80">
          <span class="inline-block px-2.5 py-0.5 rounded-lg ${totalVal > 0 ? 'bg-emerald-600 text-white shadow-xs' : 'bg-slate-200 text-slate-500'}">
            ${totalVal}
          </span>
        </td>
      </tr>
    `;

    // Filas Hijas (Detalle de cada CIE-10 para esta AO)
    if (tieneCie) {
      codigosCieKeys.forEach(cieCode => {
        const descCie = CATALOGO_CIE[cieCode] || 'Diagnóstico pediátrico';
        const valTotCie = conteosTot[cieCode] || 0;

        tbodyHtml += `
          <tr class="matrix-child-row matrix-child-${ao.codigo} hidden bg-slate-50/70 hover:bg-emerald-50/30 transition border-b border-slate-100" data-parent-ao="${ao.codigo}" data-search="${ao.codigo.toLowerCase()} ${cieCode.toLowerCase()} ${descCie.toLowerCase()}">
            <!-- Nombre y código CIE-10 con sangría -->
            <td class="py-1.5 pl-10 pr-4 sticky left-0 bg-slate-50/95 border-r border-slate-200 shadow-xs z-1">
              <div class="flex items-center gap-2">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 shrink-0"></span>
                <span class="font-mono font-bold text-[10px] px-1.5 py-0.5 rounded bg-white text-slate-700 border border-slate-200 shrink-0 shadow-2xs">${cieCode}</span>
                <span class="text-[11px] text-slate-600 truncate flex-1" title="${descCie}">${descCie}</span>
              </div>
            </td>

            <!-- Tipo -->
            <td class="py-1.5 px-3 text-center border-r border-slate-200 font-mono text-[9px] text-slate-400">
              CIE-10
            </td>
        `;

        // Conteos mensuales del CIE-10
        meses.forEach(m => {
          const esFaltante = mesesFaltantes.has(m);
          if (esFaltante) {
            tbodyHtml += `
              <td class="py-1.5 px-3 text-center border-r border-amber-100 bg-amber-50/20 font-mono text-xs text-slate-400 select-none" title="Mes ${formatearNombreMes(m)}: Sin datos registrados">
                <span class="inline-block px-1.5 py-0.5 rounded bg-slate-100 text-slate-400 text-[11px] font-semibold">-</span>
              </td>
            `;
          } else {
            const conteoMesCie = obtenerConteosCieAO(mensual[m], ao.codigo);
            const valMesCie = conteoMesCie[cieCode] || 0;
            tbodyHtml += `
              <td class="py-1.5 px-3 text-center border-r border-slate-200 font-mono text-xs ${valMesCie > 0 ? 'font-bold text-slate-800 bg-emerald-50/20' : 'text-slate-300'}">
                ${valMesCie > 0 ? `<span class="inline-block px-1.5 py-0.5 rounded bg-slate-200/80 text-slate-800 font-bold text-[11px]">${valMesCie}</span>` : '0'}
              </td>
            `;
          }
        });

        // Total acumulado del CIE-10
        tbodyHtml += `
            <td class="py-1.5 px-4 text-center font-mono font-bold text-xs bg-slate-50/90">
              <span class="inline-block px-2 py-0.5 rounded-full ${valTotCie > 0 ? 'bg-slate-200 text-slate-800 font-bold' : 'text-slate-300'} text-[11px]">
                ${valTotCie}
              </span>
            </td>
          </tr>
        `;
      });
    }
  });

  matrixTbody.innerHTML = tbodyHtml;

  // Registrar listeners para colapsar/expandir Grupos Principales (Inmunizaciones / Pediatría)
  document.querySelectorAll('.btn-toggle-group').forEach(btn => {
    btn.addEventListener('click', () => {
      const group = btn.getAttribute('data-group');
      toggleGroup(group);
    });
  });

  // Registrar listeners de expandir/colapsar para cada botón chevron de AO
  document.querySelectorAll('.btn-toggle-ao').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      const aoCode = btn.getAttribute('data-ao');
      toggleAoCie10(aoCode);
    });
  });

  // Si había estado expandido previo, sincronizar
  if (todosExpandidos) {
    expandirTodosCie10(true);
  }
}

// Alternar expansión/colapso de Grupos Principales (Inmunizaciones / Pediatría)
function toggleGroup(group, forzarEstado = null) {
  const parentRows = document.querySelectorAll(`.matrix-parent-row[data-grupo="${group}"]`);
  const chevron = document.getElementById(`chevron-group-${group}`);
  if (!parentRows.length) return;

  const deberiaMostrar = forzarEstado !== null ? forzarEstado : parentRows[0].classList.contains('hidden');

  parentRows.forEach(row => {
    const aoCode = row.getAttribute('data-ao');
    if (deberiaMostrar) {
      row.classList.remove('hidden');
      // Si el chevron individual de esta AO estaba abierto, re-mostrar sus hijos CIE-10
      const aoChevron = document.getElementById(`chevron-${aoCode}`);
      if (aoChevron && aoChevron.classList.contains('rotate-90')) {
        document.querySelectorAll(`.matrix-child-${aoCode}`).forEach(c => c.classList.remove('hidden'));
      }
    } else {
      row.classList.add('hidden');
      // Ocultar también cualquier hijo abierto de esta AO
      document.querySelectorAll(`.matrix-child-${aoCode}`).forEach(c => c.classList.add('hidden'));
    }
  });

  if (chevron) {
    if (deberiaMostrar) {
      chevron.classList.remove('-rotate-90');
    } else {
      chevron.classList.add('-rotate-90');
    }
  }
}

// Alternar expansión de una AO individual
function toggleAoCie10(aoCode, forzarEstado = null) {
  const childRows = document.querySelectorAll(`.matrix-child-${aoCode}`);
  const chevron = document.getElementById(`chevron-${aoCode}`);
  if (!childRows.length) return;

  const deberiaMostrar = forzarEstado !== null ? forzarEstado : childRows[0].classList.contains('hidden');

  childRows.forEach(row => {
    if (deberiaMostrar) {
      row.classList.remove('hidden');
    } else {
      row.classList.add('hidden');
    }
  });

  if (chevron) {
    if (deberiaMostrar) {
      chevron.classList.add('rotate-90', 'text-emerald-600');
    } else {
      chevron.classList.remove('rotate-90', 'text-emerald-600');
    }
  }
}

// Expandir o Colapsar Todos los CIE-10 globalmente
function expandirTodosCie10(expandir) {
  todosExpandidos = expandir;
  const allChildRows = document.querySelectorAll('.matrix-child-row');
  const allChevrons = document.querySelectorAll('.btn-toggle-ao i');
  const toggleBtnText = document.getElementById('toggleAllCie10Text');

  allChildRows.forEach(row => {
    if (expandir) row.classList.remove('hidden');
    else row.classList.add('hidden');
  });

  allChevrons.forEach(chev => {
    if (expandir) chev.classList.add('rotate-90', 'text-emerald-600');
    else chev.classList.remove('rotate-90', 'text-emerald-600');
  });

  if (toggleBtnText) {
    toggleBtnText.textContent = expandir ? 'Colapsar CIE-10' : 'Expandir CIE-10';
  }
}

// Botón de alternar todo en la cabecera de la matriz
const btnToggleAllCie10 = document.getElementById('btnToggleAllCie10');
if (btnToggleAllCie10) {
  btnToggleAllCie10.addEventListener('click', () => {
    expandirTodosCie10(!todosExpandidos);
  });
}

// Búsqueda en tiempo real en la Matriz con apertura automática de CIE-10
const matrixSearchInput = document.getElementById('matrixSearchInput');
if (matrixSearchInput) {
  matrixSearchInput.addEventListener('input', (e) => {
    const q = e.target.value.toLowerCase().trim();
    const parentRows = document.querySelectorAll('.matrix-parent-row');
    const childRows = document.querySelectorAll('.matrix-child-row');

    if (!q) {
      // Restaurar visibilidad de padres, hijos y grupos
      document.querySelectorAll('.btn-toggle-group').forEach(btn => {
        btn.classList.remove('hidden');
        const grp = btn.getAttribute('data-group');
        toggleGroup(grp, true);
      });
      parentRows.forEach(p => p.classList.remove('hidden'));
      childRows.forEach(c => {
        if (todosExpandidos) c.classList.remove('hidden');
        else c.classList.add('hidden');
      });
      return;
    }

    // Filtrar padres e hijos
    const parentMatches = new Set();
    const groupMatches = new Set();

    // 1. Revisar si el hijo coincide con la búsqueda
    childRows.forEach(c => {
      const search = c.getAttribute('data-search') || '';
      const parentAo = c.getAttribute('data-parent-ao');
      if (search.includes(q)) {
        c.classList.remove('hidden');
        parentMatches.add(parentAo);
      } else {
        c.classList.add('hidden');
      }
    });

    // 2. Revisar padres
    parentRows.forEach(p => {
      const ao = p.getAttribute('data-ao');
      const grp = p.getAttribute('data-grupo');
      const search = p.getAttribute('data-search') || '';
      if (search.includes(q) || parentMatches.has(ao)) {
        p.classList.remove('hidden');
        if (grp) groupMatches.add(grp);
        const chevron = document.getElementById(`chevron-${ao}`);
        if (chevron && parentMatches.has(ao)) {
          chevron.classList.add('rotate-90', 'text-emerald-600');
        }
      } else {
        p.classList.add('hidden');
      }
    });

    // 3. Mostrar/ocultar y expandir encabezados de grupo según coincidencias
    document.querySelectorAll('.btn-toggle-group').forEach(btn => {
      const grp = btn.getAttribute('data-group');
      if (groupMatches.has(grp)) {
        btn.classList.remove('hidden');
        const chev = document.getElementById(`chevron-group-${grp}`);
        if (chev) chev.classList.remove('-rotate-90');
      } else {
        btn.classList.add('hidden');
      }
    });
  });
}

// Botón Scroll to Top
const btnScrollTop = document.getElementById('btnScrollTop');
if (btnScrollTop) {
  window.addEventListener('scroll', () => {
    if (window.scrollY > 300) btnScrollTop.classList.remove('hidden');
    else btnScrollTop.classList.add('hidden');
  });
  btnScrollTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
}

// Funciones de Alerta
function showAlert(message, type) {
  alertBox.className = 'mt-3 p-3.5 rounded-xl text-xs border flex items-start gap-2.5 ';
  if (type === 'error') {
    alertBox.className += 'bg-rose-50 border-rose-200 text-rose-800';
    alertBox.innerHTML = `<i class="fa-solid fa-circle-exclamation text-rose-600 mt-0.5"></i> <div>${message}</div>`;
  } else {
    alertBox.className += 'bg-emerald-50 border-emerald-200 text-emerald-800';
    alertBox.innerHTML = `<i class="fa-solid fa-circle-check text-emerald-600 mt-0.5"></i> <div>${message}</div>`;
  }
  alertBox.classList.remove('hidden');
}

function hideAlert() {
  alertBox.classList.add('hidden');
}
