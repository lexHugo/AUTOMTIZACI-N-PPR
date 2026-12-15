from typing import Optional
from fastapi import Depends
from sqlalchemy.orm import Session

from app.infrastructure.database.session import get_db
from app.infrastructure.services.ppr1001_vacunas import PPR1001Service
from app.infrastructure.services.ppr1001_pediatria import PPR1001_Atenciones_Service
from app.infrastructure.services.pandas_his_excel_reader import PandasHISExcelReader
from app.infrastructure.repositories.sqlite_datamart_repository import SqliteDataMartRepository
from app.domain.repositories.datamart_repository import DataMartRepositoryInterface
from app.application.ports.his_excel_reader_port import HISExcelReaderPort
from app.application.ports.ppr_calculator_port import PPRCalculatorPort
from app.application.use_cases.procesar_ppr1001_use_case import ProcesarPPR1001UseCase
from app.application.use_cases.consultar_catalogo_ao_use_case import ConsultarCatalogoAOUseCase
from app.application.use_cases.consultar_salud_mental_use_case import ConsultarSaludMentalUseCase
from app.domain.repositories.salud_mental_repository import SaludMentalRepositoryInterface
from app.infrastructure.repositories.sqlite_salud_mental_repository import SqliteSaludMentalRepository
from app.infrastructure.services.catalogo_items_service import CatalogoItemsService
from app.infrastructure.services.salud_mental_service import SaludMentalService


def get_his_excel_reader() -> HISExcelReaderPort:
    """Provee el lector y filtro de archivos Excel/CSV HIS."""
    return PandasHISExcelReader()


def get_vacunas_service() -> PPRCalculatorPort:
    """Provee el servicio de cálculo de Inmunizaciones (ppr1001_vacunas.py)."""
    return PPR1001Service()


def get_pediatria_service() -> PPRCalculatorPort:
    """Provee el servicio de cálculo de Pediatría (ppr1001_pediatria.py)."""
    return PPR1001_Atenciones_Service()


def get_datamart_repository(db: Session = Depends(get_db)) -> DataMartRepositoryInterface:
    """Provee el repositorio para el Data Mart."""
    return SqliteDataMartRepository(db)


def get_procesar_ppr1001_use_case(
    reader: HISExcelReaderPort = Depends(get_his_excel_reader),
    vacunas_service: PPRCalculatorPort = Depends(get_vacunas_service),
    pediatria_service: PPRCalculatorPort = Depends(get_pediatria_service),
    datamart_repo: DataMartRepositoryInterface = Depends(get_datamart_repository),
) -> ProcesarPPR1001UseCase:
    """
    Inyecta el caso de uso principal con calculadores y repositorio de Data Mart.
    """
    return ProcesarPPR1001UseCase(
        his_reader=reader,
        vacunas_calculator=vacunas_service,
        pediatria_calculator=pediatria_service,
        historico_repo=None,
        datamart_repo=datamart_repo,
    )


def get_catalogo_items_service() -> CatalogoItemsService:
    """Provee el servicio de mapeo y enriquecimiento de códigos CPMS/CIE-10."""
    return CatalogoItemsService()


def get_consultar_catalogo_ao_use_case(
    datamart_repo: DataMartRepositoryInterface = Depends(get_datamart_repository),
    catalogo_service: CatalogoItemsService = Depends(get_catalogo_items_service),
) -> ConsultarCatalogoAOUseCase:
    """Inyecta el caso de uso para consultar el catálogo CPMS/CIE-10 por AO."""
    return ConsultarCatalogoAOUseCase(
        datamart_repo=datamart_repo,
        catalogo_service=catalogo_service,
    )


def get_salud_mental_repository(db: Session = Depends(get_db)) -> SaludMentalRepositoryInterface:
    """Provee el repositorio para el módulo de Salud Mental."""
    return SqliteSaludMentalRepository(db)


def get_salud_mental_service() -> SaludMentalService:
    """Provee el servicio de lógica de negocio de Salud Mental."""
    return SaludMentalService()


def get_consultar_salud_mental_use_case(
    salud_mental_repo: SaludMentalRepositoryInterface = Depends(get_salud_mental_repository),
    salud_mental_service: SaludMentalService = Depends(get_salud_mental_service),
) -> ConsultarSaludMentalUseCase:
    """Inyecta el caso de uso para consultar el cuadro mensual de Salud Mental."""
    return ConsultarSaludMentalUseCase(
        salud_mental_repo=salud_mental_repo,
        salud_mental_service=salud_mental_service,
    )
