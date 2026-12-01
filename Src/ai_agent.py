
from detection_engine import DetectionEngine
from security_analyzer import SecurityAnalyzer
from alert_manager import AlertManager


class CyberSOCAgent:

    def __init__(self, models_dir="../models"):

        # Initialisation des moteurs
        self.detection_engine = DetectionEngine(
            models_dir=models_dir
        )

        self.security_analyzer = SecurityAnalyzer()

        # Initialisation du gestionnaire d'alertes
        self.alert_manager = AlertManager()

        print("CyberSOC AI Agent initialized successfully!")

    def analyze_flow(self, flow):

        # 1. Détection ML
        detection = self.detection_engine.predict(flow)

        # 2. Analyse de sécurité
        analysis = self.security_analyzer.analyze(detection)

        result = {
            "detection": detection,
            "security_analysis": analysis
        }

        # 3. Enregistrer uniquement les attaques prédites
        if analysis["attack_type"] != "BENIGN":

            alert = self.alert_manager.create_alert(result)

            result["alert"] = alert

        return result
