import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class OfferGenerator:
    def __init__(self, api_key: str = None):
        self.api_key = api_key

    def generate_offer(self, business_data: Dict[str, Any], needs_profile: Dict[str, Any]) -> Dict[str, str]:
        """
        Generates personalized messages based on the business needs.
        
        Args:
            business_data: Business info.
            needs_profile: Identified needs.
            
        Returns:
            Dictionary with email, whatsapp, and script content.
        """
        logger.info(f"Generating offer for: {business_data.get('name')}")
        
        # In a real scenario, call OpenAI API here
        # prompt = f"Generate cold email for {business_data['name']}..."
        # response = openai.Completion.create(...)
        
        # TEMPLATE-BASED GENERATION (Fallback/Demo)
        name = business_data.get('name')
        category = business_data.get('category')
        
        pain_point = ""
        solution = ""
        
        if needs_profile.get("no_website"):
            pain_point = "j'ai remarqué que vous n'avez pas encore de site web professionnel, ce qui peut freiner certains clients"
            solution = "créer un site moderne et rassurant qui augmente vos réservations"
        elif needs_profile.get("broken_link"):
            pain_point = "j'ai remarqué que le lien vers votre site web ne fonctionne pas, ce qui vous fait perdre des clients chaque jour"
            solution = "réparer votre accès et remettre en ligne une vitrine performante"
        elif needs_profile.get("no_ssl"):
            pain_point = "votre site web est indiqué comme 'Non sécurisé' par Google, ce qui fait fuir les visiteurs"
            solution = "sécuriser votre site (HTTPS) pour rassurer vos clients immédiatement"
        elif needs_profile.get("bad_rating"):
            pain_point = f"j'ai vu que votre note Google est de {business_data.get('rating')}/5, ce qui impacte votre visibilité"
            solution = "remonter votre note moyenne grâce à un système de gestion d'avis automatisé"
        elif needs_profile.get("low_reviews"):
            pain_point = f"vous n'avez que {business_data.get('reviews')} avis, alors que vos concurrents en ont beaucoup plus"
            solution = "multiplier vos avis positifs pour passer devant vos concurrents sur Google"
        elif needs_profile.get("no_whatsapp"):
            pain_point = "il est impossible de vous contacter en un clic via WhatsApp sur votre site"
            solution = "installer un bouton de chat WhatsApp pour capturer 3x plus de prospects"
        elif needs_profile.get("needs_seo"):
            pain_point = "votre site n'apparaît pas assez haut dans les recherches locales"
            solution = "optimiser votre référencement pour être le premier choix dans votre ville"
        else:
            pain_point = "votre présence digitale pourrait être encore plus performante"
            solution = "booster votre visibilité locale et attirer plus de clients"

        email_body = (
            f"Bonjour,\n\n"
            f"Je suis tombé sur votre fiche {category} à {business_data.get('address', 'votre ville')} et {pain_point}.\n\n"
            f"Je peux vous aider à {solution} en moins de 7 jours.\n\n"
            f"Seriez-vous disponible pour un court échange de 5 min ?\n\n"
            f"Cordialement,"
        )
        
        whatsapp_msg = (
            f"Bonjour {name}, j'ai vu que {pain_point}. "
            f"Je peux vous aider à {solution}. Dispo pour en parler ?"
        )
        
        call_script = (
            f"INTRO: Bonjour, je suis [Votre Nom], je vous appelle concernant votre fiche Google.\n"
            f"HOOK: J'ai vu que {pain_point}.\n"
            f"VALUE: On aide les {category} à {solution}.\n"
            f"CLOSE: Avez-vous un moment demain ?"
        )
        
        return {
            "email": email_body,
            "whatsapp": whatsapp_msg,
            "call_script": call_script
        }

if __name__ == "__main__":
    gen = OfferGenerator()
    print(gen.generate_offer(
        {"name": "Pizza Luigi", "category": "Pizzeria", "rating": 3.8}, 
        {"bad_rating": True}
    ))
