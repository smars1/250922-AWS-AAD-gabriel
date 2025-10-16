# Despliegue con AWS CloudFormation


## Despliegue y actualización de la infraestructura

Para crear o actualizar la infraestructura definida en `infra.yml`, utiliza el script parametrizado:

```bash
./create_stack.sh
```

El script detecta automáticamente si el stack existe y realiza una actualización (`update-stack`) o una creación (`create-stack`) según corresponda.

### Personalización de parámetros
Puedes modificar los valores de los parámetros directamente en el script `create_stack.sh` para adaptarlos a tu entorno:

- VPC_ID
- SUBNET_ID
- INSTANCE_TYPE
- INSTANCE_NAME
- SECURITY_GROUP_ID
- LAUNCH_TEMPLATE_NAME
- AUTOSCALING_GROUP_NAME
- SUBNET1
- SUBNET2
- TAG_NAME
- LATEST_AMI_ID

### Requisitos previos
- Tener configurado el AWS CLI y las credenciales necesarias.
- Permisos para crear y actualizar recursos en AWS CloudFormation.

### Ejemplo de ejecución
```bash
chmod +x create_stack.sh
./create_stack.sh
```

---
## SSM helper

Para evitar valores hardcoded en `create_stack.sh` puedes poblar AWS Systems Manager Parameter Store con los parámetros definidos en `infra.yml` usando el script adjunto:

```bash
python3 scripts/create_ssm_params.py --template infra.yml --prefix /gabriel --region us-east-1 --profile default
```

El script creará parámetros como `/gabriel/VpcId`, `/gabriel/Subnet1`, etc., tomando los valores Default de `infra.yml`. `create_stack.sh` intentará leer primero de SSM y utilizará los valores por defecto del script si no existen en SSM.

# Requerimientos de Diseño para la Infraestructura AWS

1. **Plantilla CloudFormation**
	- El archivo de infraestructura debe llamarse `infra.yml`.
	- La plantilla debe ser clara, modular y seguir buenas prácticas de nomenclatura y organización de recursos.

2. **Red (VPC)**
	- Utilizar la VPC por defecto de la cuenta, con el ID: `vpc-086fe118b4ed5c6e4`.
	- Todos los recursos deben estar asociados explícitamente a esta VPC.

3. **Instancia EC2**
	- Crear una instancia EC2 de tipo `t3.micro` (o el tipo T3 más adecuado según necesidades).
	- Etiquetar la instancia con el nombre `Nombre`.
	- Usar la imagen más reciente de Amazon Linux 2023, seleccionada dinámicamente según la región.
	- La instancia debe estar en una subred pública de la VPC por defecto.

4. **Seguridad**
	- No utilizar pares de claves SSH para acceso.
	- Crear un rol IAM específico para la instancia, con permisos mínimos necesarios (principio de menor privilegio).
	- Asociar el rol IAM creado a la instancia EC2.
	- Asociar el grupo de seguridad por defecto de la VPC a la instancia EC2.
	- Limitar el acceso entrante solo a los puertos y direcciones IP estrictamente necesarios.

5. **Buenas Prácticas**
	- Definir salidas (`Outputs`) relevantes en la plantilla, como el ID de la instancia, IP pública, etc.
	- Documentar cada recurso con comentarios en la plantilla.
	- Validar la plantilla con herramientas como `cfn-lint` antes de su despliegue.