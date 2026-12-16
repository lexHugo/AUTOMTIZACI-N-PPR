from typing import Any, Dict, List, Optional, Set
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.domain.repositories.salud_mental_repository import SaludMentalRepositoryInterface
from app.infrastructure.models.datamart_models import (
    CatalogoItemModel,
    CitaHISModel,
    ItemDiagnosticoModel,
)


class SqliteSaludMentalRepository(SaludMentalRepositoryInterface):
    """Implementación SQLite/SQLAlchemy para las consultas de Salud Mental."""

    def __init__(self, db_session: Session):
        self.db = db_session

    @staticmethod
    def _construir_filtro_codigos(
        columna,
        codigos_cie: Set[str],
        prefijos_cie: Optional[Set[str]] = None,
    ):
        condiciones = []
        if codigos_cie:
            condiciones.append(columna.in_(codigos_cie))
        if prefijos_cie:
            for prefijo in sorted(prefijos_cie):
                if prefijo:
                    condiciones.append(columna.like(f"{prefijo}%"))
        if not condiciones:
            return None
        return or_(*condiciones)

    def obtener_meses_disponibles(self, anio: Optional[int] = None) -> Set[str]:
        query = self.db.query(CitaHISModel.mes_periodo).distinct()
        if anio is not None:
            query = query.filter(CitaHISModel.mes_periodo.like(f"{anio}-%"))
        return {r[0] for r in query.all() if r[0]}

    def obtener_items_salud_mental(
        self,
        ups_validas: Set[str],
        codigos_cie: Set[str],
        prefijos_cie: Optional[Set[str]] = None,
        anio: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        filtro_codigos = self._construir_filtro_codigos(
            ItemDiagnosticoModel.codigo_item,
            codigos_cie,
            prefijos_cie,
        )
        if not ups_validas or filtro_codigos is None:
            return []

        query = (
            self.db.query(
                CitaHISModel.mes_periodo,
                CitaHISModel.id_ups,
                CitaHISModel.edad,
                CitaHISModel.tipo_edad,
                ItemDiagnosticoModel.codigo_item,
            )
            .join(
                ItemDiagnosticoModel,
                CitaHISModel.id_cita == ItemDiagnosticoModel.id_cita,
            )
            .filter(
                CitaHISModel.id_ups.in_(ups_validas),
                filtro_codigos,
            )
        )
        if anio is not None:
            query = query.filter(CitaHISModel.mes_periodo.like(f"{anio}-%"))

        rows = query.all()
        return [
            {
                "mes_periodo": r.mes_periodo,
                "id_ups": (r.id_ups or "").strip(),
                "codigo_item": r.codigo_item.strip().upper(),
                "edad": int(r.edad or 0),
                "tipo_edad": (r.tipo_edad or "A").strip().upper(),
            }
            for r in rows
            if r.mes_periodo and r.codigo_item
        ]

    def obtener_descripciones_cie(
        self,
        codigos_cie: Set[str],
        prefijos_cie: Optional[Set[str]] = None,
    ) -> Dict[str, str]:
        filtro_codigos = self._construir_filtro_codigos(
            CatalogoItemModel.codigo_item,
            codigos_cie,
            prefijos_cie,
        )
        if filtro_codigos is None:
            return {}
        rows = (
            self.db.query(CatalogoItemModel.codigo_item, CatalogoItemModel.descripcion)
            .filter(filtro_codigos)
            .all()
        )
        return {
            r.codigo_item.strip().upper(): r.descripcion
            for r in rows
            if r.codigo_item
        }
