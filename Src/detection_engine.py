
import joblib
import pandas as pd
import numpy as np


class DetectionEngine:

    def __init__(self, models_dir="../models"):

        # Chargement du modèle
        self.model = joblib.load(
            f"{models_dir}/rf_model_multiclass.pkl"
        )

        # Chargement de l'imputer
        self.imputer = joblib.load(
            f"{models_dir}/imputer_multiclass.pkl"
        )

        # Chargement des colonnes attendues
        self.feature_columns = joblib.load(
            f"{models_dir}/multiclass_features.pkl"
        )

    def predict(self, flow):

        # Transformer le flux en DataFrame
        data = pd.DataFrame([flow])

        # Vérifier les caractéristiques manquantes
        missing = [
            col for col in self.feature_columns
            if col not in data.columns
        ]

        if missing:
            raise ValueError(
                f"Caractéristiques manquantes : {missing}"
            )

        # Garder les colonnes dans le bon ordre
        data = data[self.feature_columns]

        # Remplacer les valeurs infinies
        data = data.replace(
            [np.inf, -np.inf], np.nan
        )

        # Appliquer le même imputer qu'à l'entraînement
        data = self.imputer.transform(data)

        # Prédiction
        prediction = self.model.predict(data)[0]

        # Probabilités
        probabilities = self.model.predict_proba(data)[0]

        confidence = float(probabilities.max())

        return {
            "prediction": str(prediction),
            "confidence": round(confidence, 4)
        }
