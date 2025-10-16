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
- Tener configurado el AWS CLI y las credenciales necesarias (ej: `aws configure`).
- Permisos para crear y actualizar recursos en AWS CloudFormation, crear SSM Parameters y gestionar EC2/ELB/IAM.

## Quickstart (recomendado para laboratorios)

1) Elegir un identificador único para evitar colisiones en la misma cuenta (por ejemplo tu nombre de usuario):

```bash
USER=miusuario
STACK_NAME=lab-${USER}-stack
SSM_PREFIX=/labs/${USER}
```

2) Poblar SSM Parameter Store (opcional, facilita la configuración):

```bash
python3 scripts/create_ssm_params.py --template infra.yml --prefix "$SSM_PREFIX" --region us-east-1 --profile default
```

El script creará parámetros como `/labs/miusuario/VpcId`, `/labs/miusuario/Subnet1`, etc. Si algunos valores se dejaron vacíos en `infra.yml` (por diseño) tendrás que completar manualmente esos parámetros en SSM o pasar overrides al script.

3) Desplegar la plantilla (leerá parámetros desde SSM si existen):

```bash
STACK_NAME="$STACK_NAME" SSM_PREFIX="$SSM_PREFIX" chmod +x create_stack.sh && ./create_stack.sh
```

4) Obtener outputs y validar la aplicación:

```bash
aws cloudformation describe-stacks --stack-name $STACK_NAME --region us-east-1 --profile default --query "Stacks[0].Outputs" --output table
ALB_DNS=$(aws cloudformation describe-stacks --stack-name $STACK_NAME --region us-east-1 --profile default --query "Stacks[0].Outputs[?OutputKey=='AlbDNSName'].OutputValue" --output text)
curl -sS "http://$ALB_DNS/" | sed -n '1,200p'
```

5) Limpieza (importante para evitar cargos):

```bash
STACK_NAME=lab-${USER}-stack SSM_PREFIX=/labs/${USER} ./scripts/delete_stack.sh
```

---

### SSM notes

- `create_ssm_params.py` intenta poblar SSM con los Defaults encontrados en `infra.yml`. Si un parámetro tiene Default vacío, el script no lo llenará (evita parámetros vacíos inválidos). En ese caso edita manualmente el parámetro en la consola SSM o usa `aws ssm put-parameter`.
- `create_stack.sh` hace un `get-parameter` por cada parámetro en el prefijo y cae al valor interno por defecto si no existe.

### Naming and sharing guidance for classes

- Cada alumno debe elegir un `USER` único y usar el patrón `/labs/<USER>` para SSM y `lab-<USER>-stack` como nombre de stack.
- Evitar usar recursos con nombres globales fuera del prefijo (el ALB y TargetGroup usan nombres que incluyen el StackName internamente); el patrón propuesto protege contra colisiones.

### Troubleshooting

- Si CloudFormation falla con errores del tipo "VPC ID ... does not exist": verifica que los IDs en SSM correspondan a la región y cuenta usada. Usa `aws ec2 describe-vpcs --region <REGION>` para listar VPCs.
- Si las instancias no reciben IP pública, comprueba que las subnets indicadas tienen "Auto-assign Public IPv4" habilitado.
- Para ver eventos del stack:

```bash
aws cloudformation describe-stack-events --stack-name $STACK_NAME --region us-east-1 --profile default --max-items 50
```

---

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