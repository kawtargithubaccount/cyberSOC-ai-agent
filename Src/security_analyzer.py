#Son rôle sera de transformer une prédiction ML en une alerte compréhensible par un analyste SOC.
class SecurityAnalyzer:

    def __init__(self):

        # Gravité associée aux catégories d'attaques
        self.severity_levels = {
            "BENIGN": "NONE",
            "BOT": "HIGH",
            "DDOS": "CRITICAL",
            "DOS HULK": "CRITICAL",
            "DOS GOLDENEYE": "HIGH",
            "DOS SLOWLORIS": "HIGH",
            "DOS SLOWHTTPTEST": "HIGH",
            "PORTSCAN": "MEDIUM",
            "FTP-PATATOR": "HIGH",
            "SSH-PATATOR": "HIGH",
            "HEARTBLEED": "CRITICAL",
            "INFILTRATION": "CRITICAL",
            "WEB ATTACK - BRUTE FORCE": "HIGH",
            "WEB ATTACK - XSS": "HIGH",
            "WEB ATTACK - SQL INJECTION": "CRITICAL"
        }

        self.recommendations = {
            "BENIGN": "Aucune action nécessaire.",
            "BOT": "Analyser les communications sortantes et isoler la machine si nécessaire.",
            "DDOS": "Activer les protections anti-DDoS et examiner le trafic entrant.",
            "DOS HULK": "Limiter les connexions suspectes et examiner les services ciblés.",
            "DOS GOLDENEYE": "Surveiller les connexions et renforcer la protection du service.",
            "DOS SLOWLORIS": "Activer les protections contre les connexions lentes.",
            "DOS SLOWHTTPTEST": "Analyser les connexions HTTP anormalement longues.",
            "PORTSCAN": "Identifier la source du scan et vérifier les ports exposés.",
            "FTP-PATATOR": "Vérifier les tentatives de connexion FTP et sécuriser les comptes.",
            "SSH-PATATOR": "Vérifier les tentatives SSH et renforcer l'authentification.",
            "HEARTBLEED": "Vérifier les versions TLS/OpenSSL et appliquer les correctifs nécessaires.",
            "INFILTRATION": "Isoler la machine suspecte et lancer une investigation.",
            "WEB ATTACK - BRUTE FORCE": "Analyser les tentatives de connexion et renforcer l'authentification.",
            "WEB ATTACK - XSS": "Vérifier la validation des entrées et les protections XSS.",
            "WEB ATTACK - SQL INJECTION": "Examiner les requêtes SQL et utiliser des requêtes paramétrées."
        }

    def analyze(self, detection):

        attack = detection["prediction"].upper().strip()
        confidence = detection["confidence"]

        severity = self.severity_levels.get(
            attack, "UNKNOWN"
        )

        recommendation = self.recommendations.get(
            attack,
            "Une investigation manuelle est nécessaire."
        )

        return {
            "attack_type": attack,
            "severity": severity,
            "confidence": confidence,
            "recommendation": recommendation
        }
