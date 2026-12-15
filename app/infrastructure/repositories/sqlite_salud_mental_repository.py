from typing import Any, Dict, List, Optional, Set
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

    def obtener_meses_disponibles(self, anio: Optional[int] = None) -> Set[str]:
        query = self.db.query(CitaHISModel.mes_periodo).distinct()
        if anio is not None:
            query = query.filter(CitaHISModel.mes_periodo.like(f"{anio}-%"))
        return {r[0] for r in query.all() if r[0]}

    def obtener_items_salud_mental(
        self,
        ups_validas: Set[str],
        codigos_cie: Set[str],
        anio: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        if not ups_validas or not codigos_cie:
            return []

        query = (
            self.db.query(
                CitaHISModel.mes_periodo,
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
                ItemDiagnosticoModel.codigo_item.in_(codigos_cie),
            )
        )
        if anio is not None:
            query = query.filter(CitaHISModel.mes_periodo.like(f"{anio}-%"))

        rows = query.all()
        return [
            {
                "mes_periodo": r.mes_periodo,
                "codigo_item": r.codigo_item.strip().upper(),
                "edad": int(r.edad or 0),
                "tipo_edad": (r.tipo_edad or "A").strip().upper(),
            }
            for r in rows
            if r.mes_periodo and r.codigo_item
        ]

    def obtener_descripciones_cie(self, codigos_cie: Set[str]) -> Dict[str, str]:
        if not codigos_cie:
            return {}
        rows = (
            self.db.query(CatalogoItemModel.codigo_item, CatalogoItemModel.descripcion)
            .filter(CatalogoItemModel.codigo_item.in_(codigos_cie))
            .all()
        )
        return {
            r.codigo_item.strip().upper(): r.descripcion
            for r in rows
            if r.codigo_item
        }
