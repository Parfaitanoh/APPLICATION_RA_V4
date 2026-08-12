"""
Registre centralisé des processeurs de réconciliation.

Architecture :
  PROCESSORS[type_reco][nom_partenaire] = ClasseProcessor

Pour ajouter un nouveau partenaire :
  1. Créer le fichier partenaires/monpartenaire_payin.py (ou _payout)
  2. Importer la classe ci-dessous
  3. L'ajouter dans le dictionnaire PROCESSORS sous le type approprié

Aucun autre fichier n'a besoin d'être modifié.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Type, Any

from .cinetpay_payin import CinetpayPayinProcessor
from .cinetpay_payout import CinetpayPayoutProcessor
from .ombf_payin import OmbfPayinProcessor
from .ombf_payout import OmbfPayoutProcessor
from .bizao_payin import BizaoPayinProcessor
from .mtnci_payin import MtnciPayinProcessor
from .mtnci_payout import MtnciPayoutProcessor
from .waveci_payin import WaveciPayinProcessor
from .waveci_payout import WaveciPayoutProcessor
from .ifutur_payin import ifuturPayinProcessor
from .mtncm_payin import MtncmPayinProcessor
from .mtncm_payout import MtncmPayoutProcessor
from .ifutur_payout import IfuturPayoutProcessor
from .omci_payout import OmciPayoutProcessor
from .omci_payin import OmciPayinProcessor
from .moovci_payin import MoovciPayinProcessor
from .wavebf_payin import WavebfPayinProcessor
from .wavebf_payout import WavebfPayoutProcessor
from .wavesn_payin import WavesnPayinProcessor
from .wavesn_payout import WavesnPayoutProcessor
from .moovbf_payin import MoovbfPayinProcessor
from .moovbf_payout import MoovbfPayoutProcessor


# ---------------------------------------------------------------------------
# Registre central — source unique de vérité
# ---------------------------------------------------------------------------
# Clé niveau 1 : type de réconciliation ("Payin" | "Payout")
# Clé niveau 2 : nom affiché du partenaire (utilisé dans la selectbox)
# Valeur      : classe du processeur
# ---------------------------------------------------------------------------
PROCESSORS: Dict[str, Dict[str, Optional[Type]]] = {
    "Payment": {
        "Bizao": BizaoPayinProcessor,
        "CinetPay": CinetpayPayinProcessor,
        "Ifutur": ifuturPayinProcessor,
        "Moov CI": MoovciPayinProcessor,
        "MTN CI": MtnciPayinProcessor,
        "MTN CM": MtncmPayinProcessor,
        "OM BF": OmbfPayinProcessor,
        "Orange CI": OmciPayinProcessor,
        "Wave BF": WavebfPayinProcessor,
        "Wave CI": WaveciPayinProcessor,
        "Wave SN": WavesnPayinProcessor,
        "Moov BF": MoovbfPayinProcessor,
       # "Orange SN": OrangesnPayinProcessor,
       # "Moov CI": MoovciPayinProcessor,
       
    },
    "Transfer": {
        "CinetPay": CinetpayPayoutProcessor,
        "Ifutur": IfuturPayoutProcessor,
        "MTN CI": MtnciPayoutProcessor,
        "MTN CM": MtncmPayoutProcessor,
        "OM BF": OmbfPayoutProcessor,
        "Orange CI": OmciPayoutProcessor,
        "Wave BF": WavebfPayoutProcessor,
        "Wave CI": WaveciPayoutProcessor,
        "Wave SN": WavesnPayoutProcessor,
        "Moov BF": MoovbfPayoutProcessor,
        #"Orange SN": OrangesnPayoutProcessor,
        #"Moov CI": MoovciPayoutProcessor,

    },
}

# Ordre d'affichage des types dans la selectbox
RECO_TYPES: List[str] = ["Payment", "Transfer"]


def get_available_partners(reco_type: str) -> List[str]:
    """Retourne la liste triée des partenaires disponibles pour un type donné."""
    partners = PROCESSORS.get(reco_type, {})
    return sorted(partners.keys())


def get_processor(
    reco_type: str,
    partner: str,
    data_file,
    partner_file,
    reco_start=None,
    reco_end=None,
    reco_date=None,
):
    """
    Instancie et retourne le processeur correspondant au couple
    (type de réconciliation, partenaire).

    Le nom du fichier n'intervient plus dans la sélection.
    """
    # Compatibilité V1.1.1 : une seule date → plage d'un jour
    if reco_date is not None and reco_start is None and reco_end is None:
        reco_start = reco_date
        reco_end = reco_date

    type_map = PROCESSORS.get(reco_type)
    if type_map is None:
        raise ValueError(
            f"Type de réconciliation inconnu : « {reco_type} ». "
            f"Valeurs attendues : {', '.join(RECO_TYPES)}."
        )

    cls = type_map.get(partner)
    if cls is None:
        available = [k for k, v in type_map.items() if v is not None]
        if partner in type_map:
            raise ValueError(
                f"Le processeur « {reco_type} / {partner} » n'est pas encore implémenté. "
                f"Ajoutez la classe dans partenaires/ et référencez-la dans PROCESSORS."
            )
        raise ValueError(
            f"Partenaire « {partner} » non disponible pour le type « {reco_type} ». "
            f"Partenaires disponibles : {', '.join(available) if available else 'aucun'}."
        )

    return cls(data_file, partner_file, reco_start=reco_start, reco_end=reco_end)
