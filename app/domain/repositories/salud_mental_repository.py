from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Set


class SaludMentalRepositoryInterface(ABC):
    """Puerto de persistencia para consultas del módulo Salud Mental."""

    @abstractmethod
    def obtener_meses_disponibles(self, anio: Optional[int] = None) -> Set[str]:
        """Retorna el conjunto de meses (YYYY-MM) disponibles en el Data Mart."""
        raise NotImplementedError

    @abstractmethod
    def obtener_items_salud_mental(
        self,
        ups_validas: Set[str],
        codigos_cie: Set[str],
        prefijos_cie: Optional[Set[str]] = None,
        anio: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Retorna los ítems diagnósticos definitivos filtrados por UPS, códigos CIE-10
        puntuales y/o prefijos de rango, incluyendo edad y tipo_edad.
        """
        raise NotImplementedError

    @abstractmethod
    def obtener_descripciones_cie(
        self,
        codigos_cie: Set[str],
        prefijos_cie: Optional[Set[str]] = None,
    ) -> Dict[str, str]:
        """Consulta en `catalogo_items` las descripciones de los códigos y prefijos CIE-10."""
        raise NotImplementedError
