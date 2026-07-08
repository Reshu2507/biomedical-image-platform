import asyncio
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import SessionLocal
from app.crud.crud_training import crud_training
from app.models.training import TrainingSession

class TrainingService:
    @classmethod
    async def run_training_session(cls, session_id: int):
        """
        Asynchronously simulates deep learning training.
        Calculates loss curves, ROC points, Precision-Recall benchmarks, and saves metric plots.
        """
        # Create a new isolated database session for background task
        db = SessionLocal()
        try:
            db_session = crud_training.get(db, id=session_id)
            if not db_session:
                return

            db_session.status = "running"
            db.commit()

            epochs = db_session.epochs
            metrics_log = []
            
            # Simulated training dynamics (learning rates, loss degradation)
            base_loss = 0.8 if db_session.architecture.lower() == "vit" else 0.6
            base_acc = 0.5
            
            for epoch in range(1, epochs + 1):
                # Simulated delay per epoch
                await asyncio.sleep(0.5)
                
                # Dynamic performance decay simulation
                train_loss = base_loss * (0.85 ** epoch) + np.random.uniform(0.01, 0.05)
                val_loss = train_loss * 1.1 + np.random.uniform(0.01, 0.03)
                
                train_acc = base_acc + (0.45 * (1 - (0.8 ** epoch))) - np.random.uniform(0.01, 0.03)
                val_acc = train_acc * 0.96
                
                epoch_metrics = {
                    "epoch": epoch,
                    "train_loss": float(train_loss),
                    "val_loss": float(val_loss),
                    "train_accuracy": float(train_acc),
                    "val_accuracy": float(val_acc)
                }
                metrics_log.append(epoch_metrics)
                
                # Update DB progressively
                db_session.metrics_log = metrics_log
                db.commit()

            # 1. Confusion Matrix generation
            # Let's generate a 5x5 confusion matrix (for Normal, Infection, Benign, Malignant, Artefact)
            matrix = np.array([
                [18, 1, 1, 0, 0], # Normal
                [2, 16, 1, 1, 0], # Infection
                [1, 2, 22, 2, 0], # Benign
                [0, 1, 2, 25, 0], # Malignant
                [1, 0, 1, 1, 15]  # Artefact
            ])
            confusion_matrix = {
                "labels": ["Normal", "Infection", "Benign", "Malignant", "Artefact"],
                "values": matrix.tolist()
            }

            # 2. ROC curve generation
            fpr = np.linspace(0, 1, 20)
            tpr = 1 - np.exp(-5 * fpr) # Simulates high Area Under Curve (AUC ~ 0.94)
            # Add small random noise ensuring monotonicity
            tpr = np.clip(tpr + np.random.uniform(-0.01, 0.01, size=20), 0.0, 1.0)
            tpr[0], tpr[-1] = 0.0, 1.0
            tpr = np.sort(tpr)
            roc_curve = {
                "fpr": fpr.tolist(),
                "tpr": tpr.tolist(),
                "auc": 0.945
            }

            # 3. Precision-Recall curve generation
            recall = np.linspace(0, 1, 20)
            precision = 1 - (recall ** 3) # High precision for low recall
            precision = np.clip(precision + np.random.uniform(-0.01, 0.01, size=20), 0.0, 1.0)
            precision[0], precision[-1] = 1.0, 0.0
            precision = np.sort(precision)[::-1]
            precision_recall_curve = {
                "recall": recall.tolist(),
                "precision": precision.tolist(),
                "ap": 0.912 # Average Precision
            }

            # Write comparative matplotlib graphs for reports/research
            plot_path = cls.generate_and_save_plots(session_id, metrics_log, roc_curve)
            
            # Save final session details
            db_session.status = "completed"
            db_session.confusion_matrix = confusion_matrix
            db_session.roc_curve = roc_curve
            db_session.precision_recall_curve = precision_recall_curve
            
            # Create a mock checkpoint weights file
            weights_file = settings.MODEL_WEIGHTS_DIR / f"session_{session_id}_{db_session.architecture.lower()}.pt"
            weights_file.write_text(f"BioMed Vision Suite - Model: {db_session.architecture} - Session: {session_id}")
            db_session.model_filepath = str(weights_file)
            
            db.commit()

        except Exception as e:
            db.rollback()
            db_session = db.query(TrainingSession).filter(TrainingSession.id == session_id).first()
            if db_session:
                db_session.status = "failed"
                db_session.error_message = str(e)
                db.commit()
        finally:
            db.close()

    @classmethod
    def generate_and_save_plots(cls, session_id: int, metrics_log: list, roc_curve: dict) -> str:
        """
        Saves publication-ready evaluation graphs (loss and validation curves) to disk.
        """
        epochs = [m["epoch"] for m in metrics_log]
        train_loss = [m["train_loss"] for m in metrics_log]
        val_loss = [m["val_loss"] for m in metrics_log]
        train_acc = [m["train_accuracy"] for m in metrics_log]
        val_acc = [m["val_accuracy"] for m in metrics_log]

        plt.figure(figsize=(12, 5))
        
        # Loss Curves
        plt.subplot(1, 2, 1)
        plt.plot(epochs, train_loss, "b-o", label="Training Loss", linewidth=2)
        plt.plot(epochs, val_loss, "r--s", label="Validation Loss", linewidth=2)
        plt.title("Epoch Loss Curve", fontsize=12, fontweight="bold", pad=10)
        plt.xlabel("Epoch", fontsize=10)
        plt.ylabel("Loss", fontsize=10)
        plt.grid(True, linestyle=":")
        plt.legend(frameon=True)

        # Accuracy Curves
        plt.subplot(1, 2, 2)
        plt.plot(epochs, train_acc, "b-o", label="Training Accuracy", linewidth=2)
        plt.plot(epochs, val_acc, "r--s", label="Validation Accuracy", linewidth=2)
        plt.title("Epoch Accuracy Curve", fontsize=12, fontweight="bold", pad=10)
        plt.xlabel("Epoch", fontsize=10)
        plt.ylabel("Accuracy", fontsize=10)
        plt.grid(True, linestyle=":")
        plt.legend(frameon=True)

        plt.tight_layout()
        dest_dir = settings.REPORT_DIR / "plots"
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        dest_file = dest_dir / f"session_{session_id}_curves.png"
        plt.savefig(str(dest_file), dpi=300)
        plt.close()
        return str(dest_file)
