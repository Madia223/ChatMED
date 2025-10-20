import pandas as pd
import numpy as np
import json
import re
import logging
from datetime import datetime
from langdetect import detect, DetectorFactory
from transformers import pipeline
import warnings

# Configuration pour des résultats reproductibles
DetectorFactory.seed = 0
warnings.filterwarnings('ignore')

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("Imports et configuration terminés")
class BaseAgent:
    """Classe de base pour tous les agents"""
    def __init__(self):
        self.name = self.__class__.__name__
        logger.info(f"Initialisation de l'agent {self.name}")

    def process(self, input_data):
        raise NotImplementedError("Chaque agent doit implémenter la méthode process")

# Chargement des modèles (peut prendre quelques minutes la première fois)
print("Chargement des modèles ML...")

try:
    # Pipeline de traduction
    translation_pipeline = pipeline("translation", model="Helsinki-NLP/opus-mt-fr-en")
    print("Modèle de traduction chargé")
except Exception as e:
    print(f"Erreur chargement traduction: {e}")
    translation_pipeline = None

try:
    # Pipeline d'analyse de sentiment
    sentiment_pipeline = pipeline("sentiment-analysis", model="cardiffnlp/twitter-roberta-base-sentiment-latest")
    print("Modèle de sentiment chargé")
except Exception as e:
    print(f"Erreur chargement sentiment: {e}")
    sentiment_pipeline = None

try:
    # Pipeline d'analyse d'émotion
    emotion_pipeline = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base")
    print("Modèle d'émotion chargé")
except Exception as e:
    print(f"Erreur chargement émotion: {e}")
    emotion_pipeline = None

print("Chargement des modèles terminé")
def load_medical_knowledge():
    """Charge la base de connaissances médicale"""
    medical_kb = {
        "symptomes": {
            "fièvre": {
                "description": "Élévation de la température corporelle au-dessus de 38°C",
                "causes_possibles": ["infection virale", "infection bactérienne", "inflammation", "coup de chaleur"],
                "conseils": "Repos, hydratation abondante, paracétamol si nécessaire. Consulter si persistance > 3 jours ou température > 39°C",
                "urgence": False
            },
            "mal de tête": {
                "description": "Douleur au niveau de la tête ou du crâne",
                "causes_possibles": ["tension", "migraine", "déshydratation", "fatigue", "stress"],
                "conseils": "Repos dans un endroit calme et sombre, hydratation, antalgiques si nécessaire. Éviter les écrans.",
                "urgence": False
            },
            "toux": {
                "description": "Réflexe d'expulsion de l'air des poumons",
                "causes_possibles": ["infection respiratoire", "allergie", "reflux gastrique", "irritation"],
                "conseils": "Hydratation, miel, éviter les irritants (fumée, poussière). Consulter si persistance > 1 semaine",
                "urgence": False
            },
            "douleur thoracique": {
                "description": "Douleur dans la région de la poitrine",
                "causes_possibles": ["problème cardiaque", "problème pulmonaire", "stress", "problème musculaire"],
                "conseils": "URGENCE MÉDICALE POSSIBLE - Consulter immédiatement",
                "urgence": True
            },
            "essoufflement": {
                "description": "Difficulté à respirer ou sensation de manque d'air",
                "causes_possibles": ["problème cardiaque", "problème pulmonaire", "anémie", "anxiété"],
                "conseils": "Si soudain ou sévère: URGENCE. Sinon, repos et consultation médicale rapide",
                "urgence": True
            },
            "nausées": {
                "description": "Sensation de mal-être avec envie de vomir",
                "causes_possibles": ["problème digestif", "infection", "stress", "médicaments"],
                "conseils": "Repos, hydratation par petites gorgées, éviter les aliments gras. Consulter si persistance",
                "urgence": False
            }
        },
        "urgences": [
            "douleur thoracique intense",
            "difficulté respiratoire sévère",
            "perte de conscience",
            "saignement important",
            "douleur abdominale intense",
            "paralysie",
            "convulsions",
            "température > 40°C"
        ],
        "conseils_generaux": {
            "hydratation": "Boire 1.5-2L d'eau par jour",
            "repos": "Dormir 7-8h par nuit",
            "alimentation": "Alimentation équilibrée riche en fruits et légumes",
            "exercice": "30 minutes d'activité physique modérée par jour"
        }
    }
    return medical_kb

# Chargement de la base de connaissances
medical_knowledge = load_medical_knowledge()
print("Base de connaissances médicale chargée")
print(f"{len(medical_knowledge['symptomes'])} symptômes répertoriés")
class LanguageAgent(BaseAgent):
    """Agent de détection et traduction de langue"""
    
    def __init__(self):
        super().__init__()
        self.translator = translation_pipeline
        self.supported_languages = ['fr', 'en', 'es', 'de', 'it', 'pt']
    
    def process(self, text):
        """Détecte la langue et traduit si nécessaire"""
        try:
            detected_lang = detect(text)
            logger.info(f"Langue détectée: {detected_lang}")
            
            # Si le texte n'est pas en français, on note qu'une traduction serait nécessaire
            if detected_lang != 'fr' and detected_lang in self.supported_languages:
                return {
                    "original_text": text,
                    "translated_text": text,  # Pour la démo, on garde le texte original
                    "detected_language": detected_lang,
                    "needs_translation": True,
                    "confidence": 0.8
                }
            
            return {
                "original_text": text,
                "translated_text": text,
                "detected_language": detected_lang,
                "needs_translation": False,
                "confidence": 0.9
            }
            
        except Exception as e:
            logger.error(f"Erreur dans LanguageAgent: {e}")
            return {
                "original_text": text,
                "translated_text": text,
                "detected_language": "fr",
                "needs_translation": False,
                "error": str(e),
                "confidence": 0.5
            }

# Test de l'agent linguistique
language_agent = LanguageAgent()

# Tests
test_texts = [
    "J'ai mal à la tête depuis ce matin",
    "I have a headache since this morning",
    "Tengo dolor de cabeza desde esta mañana"
]

print("Test de l'Agent Linguistique:")
for text in test_texts:
    result = language_agent.process(text)
    print(f"Texte: '{text}'")
    print(f"Langue détectée: {result['detected_language']}")
    print(f"Traduction nécessaire: {result['needs_translation']}")
    print("-" * 50)
class MedicalAgent(BaseAgent):
    """Agent médical pour le diagnostic et les conseils"""
    
    def __init__(self):
        super().__init__()
        self.medical_kb = medical_knowledge
        self.symptom_patterns = self._build_symptom_patterns()
    
    def _build_symptom_patterns(self):
        """Construit des patterns pour reconnaître les symptômes"""
        patterns = {}
        for symptom in self.medical_kb["symptomes"].keys():
            patterns[symptom] = [
                symptom,
                symptom.replace(" ", ""),
                f"j'ai {symptom}",
                f"je ressens {symptom}",
                f"j'ai des {symptom}s",
                f"j'ai de la {symptom}",
                f"j'ai du {symptom}",
                f"je souffre de {symptom}"
            ]
        return patterns
    
    def _detect_symptoms(self, text):
        """Détecte les symptômes dans le texte"""
        text_lower = text.lower()
        detected_symptoms = []
        
        for symptom, patterns in self.symptom_patterns.items():
            for pattern in patterns:
                if pattern.lower() in text_lower:
                    detected_symptoms.append(symptom)
                    break
        
        # Détection de patterns supplémentaires
        if any(word in text_lower for word in ["température", "chaud", "frisson"]):
            if "fièvre" not in detected_symptoms:
                detected_symptoms.append("fièvre")
        
        if any(word in text_lower for word in ["respir", "souffle", "air"]):
            if "essoufflement" not in detected_symptoms:
                detected_symptoms.append("essoufflement")
                
        return detected_symptoms
    
    def _check_emergency(self, text):
        """Vérifie s'il y a des signes d'urgence"""
        text_lower = text.lower()
        for emergency_sign in self.medical_kb["urgences"]:
            if emergency_sign.lower() in text_lower:
                return True, emergency_sign
        return False, None
    
    def process(self, query):
        """Traite la requête médicale"""
        try:
            # Vérification d'urgence
            is_emergency, emergency_sign = self._check_emergency(query)
            
            if is_emergency:
                return {
                    "type": "emergency",
                    "message": f"ATTENTION: Vous mentionnez '{emergency_sign}'. Ceci peut être une urgence médicale. Contactez immédiatement les services d'urgence (15 ou 112) ou rendez-vous aux urgences.",
                    "emergency_sign": emergency_sign,
                    "confidence": "high",
                    "urgency_level": "critical"
                }
            
            # Détection des symptômes
            symptoms = self._detect_symptoms(query)
            
            if symptoms:
                response = self._generate_symptom_response(symptoms)
                urgency = self._assess_urgency(symptoms)
                return {
                    "type": "symptom_analysis",
                    "symptoms": symptoms,
                    "message": response,
                    "confidence": "medium",
                    "urgency_level": urgency
                }
            
            # Réponse générale
            return {
                "type": "general",
                "message": "Je comprends votre préoccupation. Pouvez-vous me décrire plus précisément vos symptômes ? Par exemple : depuis quand les ressentez-vous, leur intensité, ce qui les déclenche ou les soulage ?",
                "confidence": "low",
                "urgency_level": "none"
            }
            
        except Exception as e:
            logger.error(f"Erreur dans MedicalAgent: {e}")
            return {
                "type": "error",
                "message": "Désolé, j'ai rencontré une erreur lors de l'analyse. Pouvez-vous reformuler votre question ?",
                "error": str(e),
                "urgency_level": "none"
            }
    
    def _assess_urgency(self, symptoms):
        """Évalue le niveau d'urgence des symptômes"""
        for symptom in symptoms:
            if symptom in self.medical_kb["symptomes"]:
                if self.medical_kb["symptomes"][symptom].get("urgence", False):
                    return "high"
        return "low"
    
    def _generate_symptom_response(self, symptoms):
        """Génère une réponse basée sur les symptômes détectés"""
        response_parts = []
        
        response_parts.append("Basé sur vos symptômes, voici ce que je peux vous dire :\n")
        
        for symptom in symptoms:
            if symptom in self.medical_kb["symptomes"]:
                info = self.medical_kb["symptomes"][symptom]
                response_parts.append(f"**{symptom.title()}**:")
                response_parts.append(f"   • Description: {info['description']}")
                response_parts.append(f"   • Causes possibles: {', '.join(info['causes_possibles'])}")
                response_parts.append(f"   • Conseils: {info['conseils']}")
                response_parts.append("")
        
        response_parts.append("**Important**: Ces informations sont données à titre indicatif uniquement.")
        response_parts.append("Pour un diagnostic précis et un traitement approprié, consultez un professionnel de santé.")
        
        return "\n".join(response_parts)

# Test de l'agent médical
medical_agent = MedicalAgent()

# Tests
test_queries = [
    "J'ai mal à la tête depuis ce matin",
    "J'ai de la fièvre et je tousse",
    "J'ai une douleur thoracique intense",
    "Je me sens fatigué"
]

print("Test de l'Agent Médical:")
for query in test_queries:
    result = medical_agent.process(query)
    print(f"Requête: '{query}'")
    print(f"Type: {result['type']}")
    print(f"Urgence: {result['urgency_level']}")
    if 'symptoms' in result:
        print(f"Symptômes détectés: {result['symptoms']}")
    print(f"Réponse: {result['message'][:100]}...")
    print("-" * 80)
class EducationAgent(BaseAgent):
    """Agent pédagogique pour adapter le langage"""
    
    def __init__(self):
        super().__init__()
        self.simplification_rules = {
            # Termes médicaux -> termes simples
            "pathologie": "maladie",
            "symptomatologie": "ensemble des symptômes",
            "thérapeutique": "traitement",
            "diagnostic": "identification de la maladie",
            "pronostic": "évolution probable de la maladie",
            "chronique": "qui dure longtemps",
            "aigu": "qui apparaît soudainement",
            "bénin": "sans gravité",
            "malin": "grave, dangereux",
            "inflammation": "gonflement et rougeur",
            "infection": "invasion par des microbes",
            "antibiotique": "médicament contre les bactéries",
            "antalgique": "médicament contre la douleur",
            "antipyrétique": "médicament contre la fièvre",
            "posologie": "dose et fréquence du médicament"
        }
        
        self.explanation_templates = {
            "Primaire": {
                "intro": "En mots simples :",
                "complexity": "très simple",
                "sentence_length": "courte"
            },
            "Secondaire": {
                "intro": "Pour vous expliquer :",
                "complexity": "simple",
                "sentence_length": "moyenne"
            },
            "Universitaire": {
                "intro": "Voici les détails :",
                "complexity": "standard",
                "sentence_length": "normale"
            },
            "Post-universitaire": {
                "intro": "Analyse détaillée :",
                "complexity": "technique",
                "sentence_length": "longue"
            }
        }
    
    def process(self, text, user_info=None):
        """Adapte le texte selon le niveau d'éducation de l'utilisateur"""
        try:
            education_level = user_info.get("niveau_education", "Secondaire") if user_info else "Secondaire"
            age = user_info.get("age", 30) if user_info else 30
            
            # Adaptation selon le niveau d'éducation
            if education_level in ["Primaire", "Secondaire"]:
                adapted_text = self._simplify_text(text, education_level)
                adapted_text = self._add_explanations(adapted_text, education_level)
            else:
                adapted_text = text
            
            # Adaptation selon l'âge
            if age < 18:
                adapted_text = self._adapt_for_young(adapted_text)
            elif age > 65:
                adapted_text = self._adapt_for_elderly(adapted_text)
            
            return {
                "original_text": text,
                "adapted_text": adapted_text,
                "adaptation_level": education_level,
                "adaptations_applied": self._get_adaptations_applied(text, adapted_text)
            }
                
        except Exception as e:
            logger.error(f"Erreur dans EducationAgent: {e}")
            return {
                "original_text": text,
                "adapted_text": text,
                "adaptation_level": "error",
                "error": str(e)
            }
    
    def _simplify_text(self, text, education_level):
        """Simplifie le texte médical"""
        simplified = text
        
        # Remplacement des termes techniques
        for technical_term, simple_term in self.simplification_rules.items():
            pattern = r'\b' + re.escape(technical_term) + r'\b'
            simplified = re.sub(pattern, simple_term, simplified, flags=re.IGNORECASE)
        
        return simplified
    
    def _add_explanations(self, text, education_level):
        """Ajoute des explications selon le niveau"""
        if education_level == "Primaire":
            # Ajout d'explications très simples
            explanations = {
                "fièvre": "fièvre (quand le corps est trop chaud)",
                "infection": "infection (quand des microbes entrent dans le corps)",
                "inflammation": "inflammation (quand une partie du corps gonfle et fait mal)"
            }
        else:
            # Explications pour niveau secondaire
            explanations = {
                "diagnostic": "diagnostic (pour savoir quelle maladie vous avez)",
                "traitement": "traitement (les médicaments ou soins pour guérir)",
                "symptômes": "symptômes (les signes que vous ressentez quand vous êtes malade)"
            }
        
        for term, explanation in explanations.items():
            pattern = r'\b' + re.escape(term) + r'\b'
            text = re.sub(pattern, explanation, text, flags=re.IGNORECASE)
        
        return text
    
    def _adapt_for_young(self, text):
        """Adaptation pour les jeunes (< 18 ans)"""
        # Ton plus rassurant et encourageant
        if "consulter" in text.lower():
            text += "\n\n N'hésite pas à en parler avec tes parents ou un adulte de confiance."
        return text
    
    def _adapt_for_elderly(self, text):
        """Adaptation pour les personnes âgées (> 65 ans)"""
        # Instructions plus claires et répétées
        if "médicament" in text.lower():
            text += "\n\n Pensez à noter vos médicaments et leurs horaires. N'hésitez pas à demander de l'aide à votre pharmacien."
        return text
    
    def _get_adaptations_applied(self, original, adapted):
        """Identifie les adaptations appliquées"""
        adaptations = []
        if len(adapted.split()) < len(original.split()):
            adaptations.append("simplification")
        if "(" in adapted and "(" not in original:
            adaptations.append("explications_ajoutées")
        if adapted != original:
            adaptations.append("termes_techniques_remplacés")
        return adaptations

# Test de l'agent pédagogique
education_agent = EducationAgent()

# Tests avec différents profils utilisateur
test_profiles = [
    {"niveau_education": "Primaire", "age": 25, "nom": "Fortune"},
    {"niveau_education": "Universitaire", "age": 45, "nom": "Dr. Stephan"},
    {"niveau_education": "Secondaire", "age": 70, "nom": "Hissein"}
]

test_text = "Vous présentez une pathologie inflammatoire aiguë. Le diagnostic nécessite des examens complémentaires. Le traitement thérapeutique inclura des antalgiques et des antipyrétiques selon la posologie recommandée."

print("Test de l'Agent Pédagogique:")
for profile in test_profiles:
    result = education_agent.process(test_text, profile)
    print(f"Profil: {profile['nom']} - {profile['niveau_education']} - {profile['age']} ans")
    print(f"Adaptations: {result['adaptations_applied']}")
    print(f"Texte adapté: {result['adapted_text'][:150]}...")
    print("-" * 80)
class EmotionalAgent(BaseAgent):
    """Agent d'analyse émotionnelle"""
    
    def __init__(self):
        super().__init__()
        self.sentiment_analyzer = sentiment_pipeline
        self.emotion_analyzer = emotion_pipeline
        
        # Mots-clés pour différentes émotions
        self.emotion_keywords = {
            "stress": ["inquiet", "angoissé", "stress", "anxieux", "nerveux", "tendu"],
            "peur": ["peur", "panique", "terrifié", "effrayé", "crainte"],
            "tristesse": ["triste", "déprimé", "abattu", "découragé", "mélancolique"],
            "colère": ["énervé", "furieux", "irrité", "agacé", "en colère"],
            "confusion": ["perdu", "confus", "ne comprends pas", "embrouillé"],
            "douleur": ["mal", "douleur", "souffre", "fait mal", "douloureux"]
        }
        
        self.reassuring_responses = {
            "stress": "Je comprends que cette situation puisse vous stresser. Prenez le temps de respirer profondément.",
            "peur": "Il est normal d'avoir peur face à l'inconnu. Vous n'êtes pas seul(e) dans cette situation.",
            "tristesse": "Je perçois que vous traversez un moment difficile. Il est important de ne pas rester isolé(e).",
            "colère": "Je comprends votre frustration. Essayons de trouver des solutions ensemble.",
            "confusion": "Il est normal de se sentir perdu(e). Je vais essayer de vous expliquer plus clairement.",
            "douleur": "Je comprends que la douleur soit difficile à supporter. Parlons de ce qui pourrait vous soulager."
        }
    
    def process(self, text):
        """Analyse l'état émotionnel du texte"""
        try:
            # Analyse de sentiment avec le modèle
            sentiment_result = None
            if self.sentiment_analyzer:
                try:
                    sentiment_result = self.sentiment_analyzer(text)[0]
                except:
                    sentiment_result = {"label": "NEUTRAL", "score": 0.5}
            else:
                sentiment_result = {"label": "NEUTRAL", "score": 0.5}
            
            # Analyse d'émotion avec le modèle
            emotion_result = None
            if self.emotion_analyzer:
                try:
                    emotion_result = self.emotion_analyzer(text)[0]
                except:
                    emotion_result = {"label": "neutral", "score": 0.5}
            else:
                emotion_result = {"label": "neutral", "score": 0.5}
            
            # Détection de mots-clés émotionnels
            detected_emotions = self._detect_emotion_keywords(text)
            
            # Évaluation du niveau d'attention nécessaire
            needs_attention = self._assess_attention_needed(sentiment_result, emotion_result, detected_emotions)
            
            # Génération de réponse empathique
            empathic_response = self._generate_empathic_response(detected_emotions)
            
            return {
                "sentiment": sentiment_result,
                "emotion": emotion_result,
                "detected_emotions": detected_emotions,
                "needs_attention": needs_attention,
                "empathic_response": empathic_response,
                "dominant_emotion": self._get_dominant_emotion(emotion_result, detected_emotions),
                "confidence": max(sentiment_result["score"], emotion_result["score"]) if sentiment_result and emotion_result else 0.5
            }
            
        except Exception as e:
            logger.error(f"Erreur dans EmotionalAgent: {e}")
            return {
                "sentiment": {"label": "neutral", "score": 0.5},
                "emotion": {"label": "neutral", "score": 0.5},
                "detected_emotions": [],
                "needs_attention": False,
                "empathic_response": "",
                "dominant_emotion": "neutral",
                "error": str(e)
            }
    
    def _detect_emotion_keywords(self, text):
        """Détecte les mots-clés émotionnels dans le texte"""
        text_lower = text.lower()
        detected = []
        
        for emotion, keywords in self.emotion_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    detected.append(emotion)
                    break
        
        return detected
    
    def _assess_attention_needed(self, sentiment, emotion, detected_emotions):
        """Évalue si une attention particulière est nécessaire"""
        # Sentiment très négatif
        if sentiment and sentiment["label"] in ["NEGATIVE"] and sentiment["score"] > 0.7:
            return True
        
        # Émotions négatives détectées
        negative_emotions = ["stress", "peur", "tristesse", "colère", "douleur"]
        if any(emo in detected_emotions for emo in negative_emotions):
            return True
        
        # Émotion forte détectée par le modèle
        if emotion and emotion["label"] in ["fear", "sadness", "anger"] and emotion["score"] > 0.6:
            return True
        
        return False
    
    def _generate_empathic_response(self, detected_emotions):
        """Génère une réponse empathique basée sur les émotions détectées"""
        if not detected_emotions:
            return ""
        
        # Prendre la première émotion détectée pour la réponse
        primary_emotion = detected_emotions[0]
        return self.reassuring_responses.get(primary_emotion, "Je comprends que cette situation puisse être difficile pour vous.")
    
    def _get_dominant_emotion(self, emotion_result, detected_emotions):
        """Détermine l'émotion dominante"""
        if detected_emotions:
            return detected_emotions[0]
        elif emotion_result:
            return emotion_result["label"]
        else:
            return "neutral"

# Test de l'agent émotionnel
emotional_agent = EmotionalAgent()

# Tests avec différents types d'expressions émotionnelles
test_emotions = [
    "J'ai très peur, je ne sais pas ce qui m'arrive",
    "Je suis vraiment inquiet pour ma santé",
    "Ça fait tellement mal, je n'en peux plus",
    "Je me sens bien aujourd'hui, merci",
    "Je suis perdu, je ne comprends rien à ce diagnostic"
]

print("Test de l'Agent Émotionnel:")
for text in test_emotions:
    result = emotional_agent.process(text)
    print(f"Texte: '{text}'")
    print(f"Émotions détectées: {result['detected_emotions']}")
    print(f"Attention nécessaire: {result['needs_attention']}")
    print(f"Émotion dominante: {result['dominant_emotion']}")
    if result['empathic_response']:
        print(f"Réponse empathique: {result['empathic_response']}")
    print("-" * 80)
class Assistant:
    """Gestionnaire principal orchestrant tous les agents"""
    
    def __init__(self):
        logger.info("Initialisation de l'Assistant principal")
        self.language_agent = LanguageAgent()
        self.medical_agent = MedicalAgent()
        self.education_agent = EducationAgent()
        self.emotional_agent = EmotionalAgent()
        
        # Statistiques d'utilisation
        self.stats = {
            "total_queries": 0,
            "emergency_detected": 0,
            "emotions_detected": 0,
            "translations_needed": 0
        }
    
    def ask(self, user_input, user_info=None):
        """Traite une requête utilisateur en orchestrant tous les agents"""
        try:
            self.stats["total_queries"] += 1
            logger.info(f"Traitement de la requête #{self.stats['total_queries']}: {user_input[:50]}...")
            
            # 1. Analyse linguistique
            lang_result = self.language_agent.process(user_input)
            if lang_result["needs_translation"]:
                self.stats["translations_needed"] += 1
            
            processed_text = lang_result["translated_text"]
            
            # 2. Analyse émotionnelle
            emotion_result = self.emotional_agent.process(user_input)
            if emotion_result["needs_attention"]:
                self.stats["emotions_detected"] += 1
            
            # 3. Analyse médicale
            medical_result = self.medical_agent.process(processed_text)
            if medical_result["type"] == "emergency":
                self.stats["emergency_detected"] += 1
            
            # 4. Adaptation pédagogique
            education_result = self.education_agent.process(
                medical_result["message"], 
                user_info
            )
            
            # 5. Génération de la réponse finale
            final_response = self._generate_final_response(
                lang_result, medical_result, education_result, emotion_result, user_info
            )
            
            # 6. Logging de la session
            self._log_interaction(user_input, final_response, medical_result, emotion_result)
            
            return final_response, emotion_result
            
        except Exception as e:
            logger.error(f"Erreur dans Assistant.ask: {e}")
            return "Désolé, j'ai rencontré une erreur technique. Pouvez-vous reformuler votre question ?", None
    
    def _generate_final_response(self, lang_result, medical_result, education_result, emotion_result, user_info):
        """Génère la réponse finale en combinant tous les résultats"""
        
        # Salutation personnalisée
        greeting = ""
        if user_info and user_info.get("nom"):
            greeting = f"Bonjour {user_info['nom']}, "
        
        # Réponse empathique si nécessaire
        empathy_part = ""
        if emotion_result["needs_attention"] and emotion_result["empathic_response"]:
            empathy_part = f"{emotion_result['empathic_response']}\n\n"
        
        # Message principal adapté
        main_message = education_result["adapted_text"]
        
        # Ajout d'éléments contextuels
        context_additions = []
        
        # Si traduction détectée
        if lang_result["needs_translation"]:
            context_additions.append(f"\n\n (J'ai détecté que vous écriviez en {lang_result['detected_language']})")
        
        # Informations sur les antécédents si pertinents
        if (user_info and user_info.get("antecedents") and 
            medical_result["type"] == "symptom_analysis" and 
            medical_result["urgency_level"] != "critical"):
            context_additions.append(f"\n\nCompte tenu de vos antécédents médicaux ({user_info['antecedents']}), je vous recommande de consulter votre médecin traitant.")
        
        # Contact d'urgence si état émotionnel préoccupant
        if (emotion_result["needs_attention"] and 
            user_info and user_info.get("urgence_contact")):
            context_additions.append(f"\n\nSi vous vous sentez vraiment mal, n'hésitez pas à contacter: {user_info['urgence_contact']}")
        
        # Construction de la réponse finale
        final_response = greeting + empathy_part + main_message + "".join(context_additions)
        
        return final_response
    
    def _log_interaction(self, user_input, response, medical_result, emotion_result):
        """Enregistre l'interaction pour analyse ultérieure"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_input_length": len(user_input),
            "response_length": len(response),
            "medical_type": medical_result["type"],
            "urgency_level": medical_result.get("urgency_level", "none"),
            "emotion_detected": emotion_result["dominant_emotion"],
            "needs_attention": emotion_result["needs_attention"]
        }
        logger.info(f"Interaction logged: {log_entry}")
    
    def get_stats(self):
        """Retourne les statistiques d'utilisation"""
        return self.stats.copy()
    
    def reset_stats(self):
        """Remet à zéro les statistiques"""
        self.stats = {
            "total_queries": 0,
            "emergency_detected": 0,
            "emotions_detected": 0,
            "translations_needed": 0
        }

# Initialisation de l'assistant principal
assistant = Assistant()
print(" Assistant médical intelligent initialisé avec succès!")
print("Tous les agents sont opérationnels:")
print("Agent Linguistique")
print("Agent Médical") 
print("Agent Pédagogique")
print("Agent Émotionnel")
print("Assistant Principal")
# Tests complets du système multi-agent
def test_complete_system():
    """Teste le système complet avec différents scénarios"""
    
    # Profils utilisateur de test
    test_profiles = [
        {
            "nom": "Stephan Tincho",
            "age": 28,
            "niveau_education": "Universitaire",
            "antecedents": "Asthme léger",
            "langue": "Français"
        },
        {
            "nom": "Hissein Brahim", 
            "age": 65,
            "niveau_education": "Primaire",
            "antecedents": "Hypertension, diabète",
            "urgence_contact": "Dr. Brahim - 6 20 76 71 54"
        },
        {
            "nom": "Fortune Stephan",
            "age": 35,
            "niveau_education": "Post-universitaire",
            "antecedents": "Aucun",
            "langue": "Anglais"
        }
    ]
    
    # Scénarios de test
    test_scenarios = [
        {
            "query": "J'ai mal à la tête depuis ce matin et j'ai un peu de fièvre",
            "profile_index": 0,
            "expected_type": "symptom_analysis"
        },
        {
            "query": "J'ai très peur, j'ai une douleur dans la poitrine qui me fait très mal",
            "profile_index": 1,
            "expected_type": "emergency"
        },
        {
            "query": "Je me sens fatigué ces derniers temps, est-ce normal ?",
            "profile_index": 2,
            "expected_type": "hopital general"
        },
        {
            "query": "Je suis vraiment inquiet, je tousse beaucoup et j'ai du mal à respirer",
            "profile_index": 0,
            "expected_type": "symptom_analysis"
        }
    ]
    
    print("TESTS COMPLETS DU SYSTÈME MULTI-AGENT")
    print("=" * 80)
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n TEST {i}: {scenario['query']}")
        print("-" * 60)
        
        profile = test_profiles[scenario['profile_index']]
        print(f"Profil utilisateur: {profile['nom']} ({profile['age']} ans, {profile['niveau_education']})")

        
        # Traitement par l
test_complete_system()