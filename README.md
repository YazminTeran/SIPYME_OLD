Guía para el montaje de Proyecto SiPymes

Como Instalar Proyecto Si Pymes en Debian 12:

* Primero debemos actualizar y refrescar tu índice de paquetes.
  
  `sudo apt update`
  
* Instalación de Paquetes Esenciales: 
    
	(Dentro de esta línea trabajaremos con postgresql si quieres cambiar a Mysql u otro gestor de base de datos eliminar postgesql y sustituir por otro.)
    
	`sudo apt install build-essential python3-dev python3-pip python3-venv nginx supervisor postgresql libpq5 libpq-dev`
  
  * Activamos el servicio PostgreSQL utilizando el siguiente comando.
    
	`sudo systemctl is-enabled postgresql` <- Con este comando activamos el servicio.
    
	`sudo systemctl status postgresql` <- Con este comando revisamos su estado.
  * Activamos el servicio Nginx utilizando el siguiente comando. (Opcional.)
    
	`sudo systemctl is-enabled nginx`
    
	`sudo systemctl status nginx`
  * Por último, Activamos el Supervisor utilizando el siguiente comando. (Opcional.)
    
	`sudo systemctl is-enabled supervisor`
    
	`sudo systemctl status supervisor`
	
* Clonación de Proyecto. (si el proyecto no está clonado en el servidor.)
  
  * Set Up Clave SSH:
    
	Las claves SSH se usan para establecer una conexión segura entre el pc y Github. Para crear la clave se ha de seguir los siguientes pasos en terminal (en mac) o en cmd (en windows).

    `ssh-keygen -t rsa -C "your_email@youremail.com" (sustituir "your_email@youremail.com" por el email que se puso al crear la cuenta de github).`

    Esto devolverá lo siguiente:

    `Generating public/private rsa key pair. Enter file in which to save the key. C/Users/your_user_directory/.ssh/id_rsa) Hacemos click en enter porque queremos que guarde la clave en el directorio por defecto. Guardará la clave ssh en el directorio .ssh dentro de nuestra carpeta de usuario.`

    Ahora nos dirá: `Enter passphrase (empty for no passphrase)` No hay por qué indicar nada. Enter.

    Y nos dirá que la volvamos a introducir o darle a enter si lo dejamos en blanco antes.

    Esto devolverá algo así.

    `Your identification has been saved in /Users/your_user_directory/.ssh/id_rsa. Your public key has been saved in /Users/your_user_directory/.ssh/id_rsa.pub`

    Debemos copiar la clave ssh. Para ello debemos introducir en la terminal lo siguiente o seguir los pasos indicados en windows:
    Hay que dirigirse a la ruta `.ssh/id_rsa.pub` y copiar el código que haya dentro.

  * Situar la clave SSH en Github.
    
	Se debe ir a GitHub y Asignar la clave SHH.
    
  * Comprobación
    
	Para comprobar que todo se ha hecho correctamente se debe introducir lo siguiente en la línea de comandos.
    
	`ssh -T git@github.com`
    
	Lo cual devolverá algo así
    
	`The authenticity of host ´github.com (123.123.123.123) can't be established. RSa key fingerprint is....... Are you sure you want to continue connecting (yes/no)`
    
	Escribe yes.
    
	Y eso devolverá
    
	`Hi 'username'! You've succesfully authenticated, ....`
    
	Llegados a este punto nuestro pc ya será capaz de conectarse al servidor de github Ahora debemos clonar el proyecto.
	
	`git clone rutaproporcionadapor@github.com`

* Instalación de Django por PIP
  
  Entramos a la carpeta donde se haya clonado el proyecto y dentro de ella escribiremos lo siguiente.
  
  `python3 -m venv venv`
  
  Con esto crearemos el entorno virtual.
  
  Activacion de Entrono virtual.
  
  `source venv/bin/activate`
  
  Instalamos Django
  
  `pip install django`
  
  Instalamos psycopg2 (Conector de base de datos para PostgreSQL)
  
  `pip install psycopg2`
	
* Configuración de Base de datos PostgreSQL:
  
  Ingresamos al Shell:
  
  `sudo -u postgres psql`
  
  Creamos Usuario: (Recordar el usuario y contraseña la usaremos mas adelante.)
  
  `CREATE USER django WITH PASSWORD 'p4ssw0rd';`
  
  Creamos DB: (Recordar el nombre.)
  
  `CREATE DATABASE djangodb OWNER django;`
  
  Para realizar Consultas:
  
  `\du` <- Para consultar Usuarios.
  
  `\l` <- Para consultar db.
  
  Para Salir.
  
  `quit`

* Instalación de Requisitos del Proyecto:
  
  Ejecutamos el siguiente comando dentro del proyecto y con el entorno virtual activado. esto instalara las librerías necesarias.
  (Nota: Pueden faltar algunas si no están ingresadas en el archivo requirements habrá que instalar manualmente. con el comando `pip install`)
  
  `pip install -r requirements.txt`

* Generación de clave secreta  para el proyecto.
  
  Si no esta activado el entorno lo activamos.
  
  `source venv/bin/activate`
  
  Ejecutamos el siquiente comando.
  
  `python3 -c 'from django.core.management.utils import get_random_secret_key;`
  
  y
  
  `print(get_random_secret_key())'`
  
  Copiamos el código generado.
	
* Configuración del proyecto.
  
  abrimos el documento
  
  `nano sipymes/settings.py`
  
  buscamos la variable SECRET_KEY y copiamos el código que anteriormente generamos.
  ejem:
  
  `SECRET_KEY = 'fzahzbm*wrxoleqb0^-3%%tf^y!b6lsc5-c#2^@#s6gkyrl2ef'`
  Buscamos ALLOWED_HOSTS y añadimos las ip y dominios permitidos.
  
  `ALLOWED_HOSTS = ['127.0.0.1','localhost','ippublica','nombredeldominio']`
  Buscamos configuración de DataBases DATABASES eliminamos todo y ponemos lo siguiente.
  Si la base de datos es distinta a PostgreSQL modificamos el ENGINE con el que necesita la base de datos.
  Modificamos NAME (Nombre Base de datos), USER, PASSWORD con los datos que creamos en la base de datos.
  
  ```
  DATABASES = {
      'default': {
          'ENGINE': 'django.db.backends.postgresql_psycopg2',
          'NAME': 'djangodb',
          'USER': 'django',
          'PASSWORD': 'p4ssw0rd',
          'HOST': '127.0.0.1',
          'PORT': '5432',
      }
  }
  ```
	 
* Migrar Base de datos y generar archivos estáticos.
  
  Ejecutamos los siguientes comandos.
  
  `python3 manage.py makemigrations` <- Genera archivos estáticos.
  
  `python3 manage.py makemigrations data` <- Genera base de datos.
  
  `python3 manage.py migrate` <- Migrar.

* Ejecutar el Proyecto.

  `python3 manage.py runserver 0.0.0.0:8080`
