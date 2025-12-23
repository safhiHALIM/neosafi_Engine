import logging
from typing import Dict, Any, List, Tuple

logger = logging.getLogger(__name__)

class OfferGenerator:
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.pain_point_templates = self._init_pain_points()
    
    def _init_pain_points(self) -> Dict[str, List[Tuple[str, str]]]:
        """Initialize pain point and solution templates for different needs."""
        return {
            "no_website": [
                (
                    "vous n'avez pas encore de site web professionnel visible en ligne",
                    "créer une vitrine digitale moderne qui capture vos clients 24/7"
                ),
                (
                    "votre absence en ligne vous fait perdre des prospects qualifiés",
                    "mettre en place une présence web qui booste vos réservations"
                ),
            ],
            "broken_link": [
                (
                    "votre site web est actuellement inaccessible et vous fait perdre des clients chaque jour",
                    "rétablir votre présence en ligne et regagner votre trafic perdu"
                ),
                (
                    "les clients ne peuvent pas accéder à votre site, ce qui bloque vos ventes",
                    "remettre en place une vitrine performante et accessible"
                ),
            ],
            "no_ssl": [
                (
                    "Google marque votre site comme 'Non sécurisé', ce qui effraie vos visiteurs",
                    "sécuriser votre site (HTTPS) pour restaurer la confiance de vos clients"
                ),
                (
                    "les navigateurs affichent un avertissement de sécurité qui repousse 70% de vos visiteurs",
                    "obtenir un certificat SSL valide et augmenter votre taux de conversion"
                ),
            ],
            "bad_rating": [
                (
                    f"votre note Google est une vraie limite pour attirer de nouveaux clients",
                    "mettre en place une stratégie de gestion d'avis pour remonter votre notation"
                ),
                (
                    "une faible moyenne vous handicape face à vos concurrents locaux",
                    "améliorer systématiquement vos avis clients et votre crédibilité"
                ),
            ],
            "low_reviews": [
                (
                    "vous avez très peu d'avis comparé à vos concurrents, ce qui affecte votre visibilité",
                    "générer rapidement des avis positifs pour dépasser vos concurrents"
                ),
                (
                    "le manque d'avis clients rend votre fiche moins attractive aux yeux des prospects",
                    "accumuler des témoignages qui prouveront votre qualité"
                ),
            ],
            "no_whatsapp": [
                (
                    "vos clients ne peuvent pas vous joindre facilement via WhatsApp, votre canal préféré",
                    "installer un bouton WhatsApp pour capturer 3x plus d'appels commerciaux"
                ),
                (
                    "vous manquez des opportunités de vente par le canal le plus utilisé",
                    "ajouter une ligne de communication WhatsApp directe et instantanée"
                ),
            ],
            "needs_seo": [
                (
                    "votre site n'apparaît pas assez haut dans les résultats locaux de Google",
                    "optimiser votre SEO local pour être le premier résultat de votre ville"
                ),
                (
                    "les prospects ne vous trouvent pas malgré une bonne offre",
                    "améliorer votre visibilité en ligne pour attirer un trafic qualifié"
                ),
            ],
            "slow_website": [
                (
                    "votre site est lent et fait fuir les visiteurs impatients",
                    "accélérer significativement votre site pour retenir les clients"
                ),
                (
                    "la lenteur de votre site augmente vos taux de rebond",
                    "optimiser les performances et améliorer l'expérience utilisateur"
                ),
            ],
        }
    
    def _validate_business_data(self, business_data: Dict[str, Any]) -> bool:
        """Validate that business data has required fields."""
        required = ["name", "category"]
        for field in required:
            if not business_data.get(field):
                logger.warning(f"Missing required field: {field}")
                return False
        return True
    
    def _get_priority_need(self, needs_profile: Dict[str, Any]) -> Tuple[str, str, str]:
        """
        Get the highest priority need based on impact.
        Returns: (need_key, pain_point, solution)
        """
        priority_order = [
            "no_website",
            "broken_link", 
            "no_ssl",
            "bad_rating",
            "low_reviews",
            "slow_website",
            "no_whatsapp",
            "needs_seo"
        ]
        
        for need in priority_order:
            if needs_profile.get(need):
                pain_point, solution = self._get_pain_point(need, list(self.pain_point_templates[need]))
                return need, pain_point, solution
        
        return "generic", "votre présence digitale pourrait être optimisée", "améliorer votre stratégie de visibilité locale"
    
    def _get_pain_point(self, need_key: str, templates: List[Tuple[str, str]]) -> Tuple[str, str]:
        """Get a pain point and solution template for a need."""
        import random
        if need_key in self.pain_point_templates and self.pain_point_templates[need_key]:
            return random.choice(self.pain_point_templates[need_key])
        return ("Amélioration nécessaire", "avancer ensemble")

    def generate_offer(self, business_data: Dict[str, Any], needs_profile: Dict[str, Any]) -> Dict[str, str]:
        """
        Generates personalized messages based on actual business needs and data.
        
        Args:
            business_data: Business info with name, category, address, rating, reviews.
            needs_profile: Identified needs profile.
            
        Returns:
            Dictionary with email, whatsapp, and call_script content.
        """
        logger.info(f"Generating offer for: {business_data.get('name')}")
        
        if not self._validate_business_data(business_data):
            logger.error("Invalid business data provided")
            return {"email": "", "whatsapp": "", "call_script": ""}
        
        name = business_data.get('name', 'Entrepreneur')
        category = business_data.get('category', 'business')
        address = business_data.get('address', 'votre région')
        
        need_key, pain_point, solution = self._get_priority_need(needs_profile)
        
        email_body = (
            f"Bonjour,\n\n"
            f"Lors de ma prospection auprès des {category} à {address}, j'ai remarqué que {pain_point}.\n\n"
            f"En tant que spécialiste du digital local, je peux vous aider à {solution}. "
            f"Beaucoup de professionnels comme vous ont déjà augmenté leur chiffre d'affaires en adressant ce point.\n\n"
            f"Auriez-vous 15 minutes cette semaine pour en discuter sans engagement ?\n\n"
            f"Cordialement,"
        )
        
        whatsapp_msg = (
            f"Bonjour {name} 👋 J'ai vu que {pain_point}. "
            f"Je peux vous aider à {solution} rapidement. "
            f"Vous avez 5 min pour en parler ?"
        )
        
        call_script = (
            f"INTRO: Bonjour {name}, c'est [Votre Nom]. J'appelle les {category} de {address} pour une proposition rapide.\n"
            f"HOOK: J'ai vu que {pain_point}.\n"
            f"VALUE: On aide spécifiquement les {category} à {solution}. Ça prend environ 2 semaines.\n"
            f"SOCIAL_PROOF: Nous travaillons avec environ 15-20 {category} par mois dans votre secteur.\n"
            f"CLOSE: Ça vous intéresse ? On peut voir ça rapidement ?"
        )
        
        return {
            "email": email_body,
            "whatsapp": whatsapp_msg,
            "call_script": call_script,
            "primary_need": need_key,
            "pain_point": pain_point,
            "solution": solution
        }

if __name__ == "__main__":
    gen = OfferGenerator()
    print(gen.generate_offer(
        {"name": "Pizza Luigi", "category": "Pizzeria", "rating": 3.8}, 
        {"bad_rating": True}
    ))
