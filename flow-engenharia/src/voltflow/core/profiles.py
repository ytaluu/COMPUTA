"""Perfis de atividade na Engenharia Elétrica calibrados para o estado de flow."""

from __future__ import annotations

from voltflow.core.models import ElectricalProfile

ELECTRICAL_PROFILES: dict[str, ElectricalProfile] = {
    "esquematico": ElectricalProfile(
        key="esquematico",
        name="Esquemático & PCB",
        description="Captura de esquemáticos, roteamento de trilhas, DRC/ERC e revisão de footprints.",
        break_ratio=0.22,
        eye_rest_threshold_min=45,
        recommended_min_block_min=45,
        preflight_checklist=(
            "Datasheets e pinagens críticas abertos localmente",
            "Regras de projeto (largura de trilha, clearance, camadas) definidas",
            "Notificações silenciadas para bloco contínuo de roteamento",
        ),
    ),
    "calculo": ElectricalProfile(
        key="calculo",
        name="Cálculo & Dimensionamento",
        description="Dimensionamento de cabos, proteções, curto-circuito, potência e seletividade.",
        break_ratio=0.20,
        eye_rest_threshold_min=50,
        recommended_min_block_min=40,
        preflight_checklist=(
            "Tensão nominal, potência/corrente de carga e fator de potência em mãos",
            "Norma aplicável definida (ex.: NBR 5410, NBR 14039, IEC)",
            "Critério de pronto explícito para o memorial de cálculo",
        ),
    ),
    "simulacao": ElectricalProfile(
        key="simulacao",
        name="Simulação & Firmware",
        description="SPICE/Simulink/PSIM, malhas de controle, código embarcado e CLP.",
        break_ratio=0.20,
        eye_rest_threshold_min=45,
        recommended_min_block_min=35,
        preflight_checklist=(
            "Hipótese da simulação ou bug a validar escrita em 1 frase",
            "Parâmetros iniciais e condições de contorno anotados",
            "Ambiente de build/simulador pronto antes de iniciar o timer",
        ),
    ),
    "bancada": ElectricalProfile(
        key="bancada",
        name="Bancada & Ensaio",
        description="Montagem, testes com osciloscópio/multímetro, depuração de protótipo e comissionamento.",
        break_ratio=0.25,
        eye_rest_threshold_min=60,
        recommended_min_block_min=30,
        preflight_checklist=(
            "Limites de segurança elétrica (tensão, limite de corrente da fonte, EPI) checados",
            "Pontos de medição e forma de onda esperada definidos",
            "Bancada limpa para evitar curtos acidentais por distração",
        ),
    ),
    "normas": ElectricalProfile(
        key="normas",
        name="Normas, BOM & Documentação",
        description="Lista de materiais (BOM), laudos, diagramas unifilares finais e revisão normativa.",
        break_ratio=0.18,
        eye_rest_threshold_min=40,
        recommended_min_block_min=25,
        preflight_checklist=(
            "Lista de itens ou capítulos a fechar delimitada",
            "Template ou norma de referência aberto no primeiro monitor",
            "Definir micro-entrega clara para evitar fadiga mecânica",
        ),
    ),
}


def get_profile(key: str) -> ElectricalProfile:
    """Retorna um perfil elétrico pela chave ou lança ValueError amigável."""
    normalized = key.strip().lower()
    if normalized not in ELECTRICAL_PROFILES:
        valid = ", ".join(ELECTRICAL_PROFILES.keys())
        raise ValueError(f"Perfil elétrico inválido '{key}'. Opções: {valid}")
    return ELECTRICAL_PROFILES[normalized]


def list_profiles() -> list[ElectricalProfile]:
    """Retorna todos os perfis elétricos disponíveis."""
    return list(ELECTRICAL_PROFILES.values())
