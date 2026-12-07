from typing import Any, Dict, List, Optional


class CatalogoItemsService:
    """
    Servicio encargado de la lógica de mapeo y enriquecimiento de códigos
    CPMS y CIE-10 asociados a las Actividades Operativas del PPR1001.
    """

    AO_ITEMS_CONFIG: Dict[str, List[Dict[str, str]]] = {
        "3325401": [
            {"codigo": "90722", "criterio": "Dx: D • Lab: 3 • Edad < 12 meses"},
        ],
        "3325402": [
            {"codigo": "90707", "criterio": "Dx: D • Lab: 1 • Edad: 1 año (12-23m)"},
        ],
        "3325403": [
            {"codigo": "90701", "criterio": "Dx: D • Lab: DA • Edad: 4 años (48-59m)"},
        ],
        "3325404": [
            {"codigo": "90585", "criterio": "BCG • Dx: D • Lab: vacío o 1 • Edad <= 28 días"},
            {"codigo": "90744", "criterio": "HvB • Dx: D • Lab: vacío o 1 • Edad <= 28 días"},
        ],
        "3325405": [
            {"codigo": "90657", "criterio": "Dx: D • Lab: DU • Edad: 2 años"},
        ],
        "3325406": [
            {"codigo": "90658", "criterio": "Dx: D • Lab: DU • Edad: 3 años (36-47m)"},
        ],
        "3325407": [
            {"codigo": "90670", "criterio": "Dx: D • Lab: 3 • Edad < 1 año"},
        ],
        "3325408": [
            {"codigo": "T881", "criterio": "ESAVI • Dx: P, D o R"},
        ],
        "3325508": [
            {"codigo": "Z001", "criterio": "Alto Riesgo • Dx: D o R • UPS: 301202 o 303712"},
        ],
        # --- MORBILIDAD INFANTIL & PEDIATRÍA (16 AOs) ---
        "3331501": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in ["D509", "D649"]
        ],
        "3341401": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in ["B680", "B681", "B689", "B779", "B780", "B79X", "B80X", "A071", "A06", "B829"]
        ],
        "3331101": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in ["J00X", "J040", "J041", "J042", "J060", "J068", "J069", "J209"]
        ],
        "3331102": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in ["J020", "J029", "J030", "J038", "J039"]
        ],
        "3331103": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in ["H650", "H651", "H660", "H669"]
        ],
        "3331104": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in ["J010", "J011", "J012", "J013", "J014", "J019"]
        ],
        "3331105": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in ["J129", "J159", "J181"]
        ],
        "nuemonia": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in [
                "A369", "A370", "A371", "A378", "A379", "J120", "J121", "J122",
                "J123", "J128", "J13X", "J14X", "J150", "J151", "J152", "J153",
                "J154", "J157", "J158", "J160", "J168",
            ]
        ],
        "3331301": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 2 meses"}
            for c in [
                "J050", "J051", "J851", "J860", "J869", "J90X", "J939", "J100",
                "J110", "J155", "J156", "J180", "J181", "J182", "J188",
            ]
        ],
        "3331305": [
            {"codigo": c, "criterio": "Dx: D o R • Edad 2 meses a < 5 años"}
            for c in [
                "J050", "J051", "J851", "J860", "J869", "J90X", "J939", "J100",
                "J110", "J155", "J156", "J180", "J181", "J182", "J188",
            ]
        ],
        "3331502": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in [
                "J210", "J211", "J218", "J219", "J440", "J441", "J448", "J449",
                "J450", "J451", "J459", "J46X",
            ]
        ],
        "3331201": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in [
                "A009", "A010", "A011", "A012", "A013", "A014", "A020", "A040",
                "A041", "A049", "A059", "A070", "A072", "A08", "A082", "A083",
                "A084", "A090", "A099",
            ]
        ],
        "3331203": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in ["A030", "A039", "A042", "A043", "A045", "A060"]
        ],
        "3331204": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in ["A09X"]
        ],
        "3331401": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in [
                "A009", "A010", "A011", "A012", "A013", "A014", "A020", "A040",
                "A041", "A049", "A059", "A070", "A072", "A08", "A082", "A083",
                "A084", "A090", "A099", "E86X",
            ]
        ],
        "3331305_shock": [
            {"codigo": c, "criterio": "Dx: D o R • Edad < 5 años"}
            for c in [
                "A009", "A010", "A011", "A012", "A013", "A014", "A020", "A040",
                "A041", "A049", "A059", "A070", "A072", "A08", "A082", "A083",
                "A084", "A090", "A099", "E86X", "R571", "E872", "K560",
            ]
        ],
    }

    @staticmethod
    def normalizar_codigos_filtro(codigos: Optional[str]) -> Optional[List[str]]:
        """Convierte una cadena separada por comas en una lista normalizada de códigos."""
        if not codigos:
            return None
        lista = [c.strip().upper() for c in codigos.split(",") if c and c.strip()]
        return lista or None

    def obtener_codigos_ao(self, codigo_ao: str) -> List[Dict[str, str]]:
        """Retorna los códigos CPMS/CIE-10 y criterios configurados para una AO."""
        return self.AO_ITEMS_CONFIG.get((codigo_ao or "").strip(), [])

    def enriquecer_items_ao(
        self,
        codigo_ao: str,
        catalogo_rows: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Combina los códigos de la AO con las descripciones recuperadas de catalogo_items."""
        config_items = self.obtener_codigos_ao(codigo_ao)
        if not config_items:
            return []

        por_codigo = {
            (row.get("codigo_item") or "").strip().upper(): row
            for row in catalogo_rows
        }

        resultado: List[Dict[str, Any]] = []
        for cfg in config_items:
            cod = cfg["codigo"].strip().upper()
            cat = por_codigo.get(cod)
            tipo_fallback = "CPMS" if cod.replace(".", "").isdigit() else "CIE10"
            resultado.append(
                {
                    "codigo_item": cod,
                    "tipo_codigo": cat["tipo_codigo"] if cat else tipo_fallback,
                    "descripcion": (
                        cat["descripcion"]
                        if cat
                        else "Sin descripción registrada en catalogo_items"
                    ),
                    "criterio": cfg.get("criterio", "-"),
                    "encontrado_en_catalogo": cat is not None,
                }
            )
        return resultado
