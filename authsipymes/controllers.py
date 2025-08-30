import jwt
from datetime import datetime, timedelta
from sipymes.settings import SECRET_KEY
from data import models
from utils.controllers import UtilsCtrl

class AuthCtrl():

    @classmethod
    def generate_jwt_token(cls, user_id):
        now = UtilsCtrl.getTimeData()

        payload = {
            'exp': datetime.utcnow() + timedelta(days=1)
        }

        token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')  # 'secreto' es la clave secreta para firmar el token

        user = models.User.objects.get(id = user_id)

        user.jwt = token
        user.last_login = now
        user.jwt_updated_at = now
        user.updated_at = now
        user.save()

        return token

    @classmethod
    def validate_jwt_token(cls, request):
        try:
            if 'Authorization' not in request.headers:
                return {
                    'code': 'unauthorized',
                    'message': 'Debe iniciar sesión para acceder al recurso'
                }

            token = request.headers['Authorization'].strip().split(" ")[1]
            jwt.decode(token, SECRET_KEY, algorithms=['HS256'])

            user = models.User.objects.get(jwt = token)

            data = {
                'user_id': user.id,
                'enterprise_id': user.enterprise.id,
            }

            return data

        except jwt.ExpiredSignatureError:
            token = request.headers['Authorization'].strip().split(" ")[1]
            try:
                user = models.User.objects.get(jwt = token)
                new_token = cls.generate_jwt_token(user.id)

                return {
                    'user_id': user.id,
                    'enterprise_id': user.enterprise.id,
                    'new_token': new_token
                }
            except models.User.DoesNotExist:
                return {
                    'code': 'invalid_token',
                    'message': 'Debe iniciar sesión para acceder al recurso'
                }

        except jwt.InvalidTokenError:
            return {
                'code': 'invalid_token',
                'message': 'Debe iniciar sesión para acceder al recurso'
            }

        except models.User.DoesNotExist:
            return {
                'code': 'invalid_token',
                'message': 'Debe iniciar sesión para acceder al recurso'
            }
