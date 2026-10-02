from app.database.celery_app import celery

class TrainModel:
    @staticmethod
    @celery.task(max_retries=3)
    def supervised(
        type : str
    ):
        if type == "regression":
            pass
        elif type == "classification":
            pass

    @staticmethod
    @celery.task(max_retries=3)
    def unsupervised():
        pass