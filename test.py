"""import json
import paramiko

class StorageNodeTester:
    def __init__(self, ip, user, password):
        self.ip = ip
        self.user = user
        self.password = password
        self.client = paramiko.SSHClient()
        # Acepta automáticamnte la llave SSH del servidor
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    def conectar(self):
        print(f'Contectando al equipo de almacenamiento {self.ip}...')
        self.client.connect(self.ip, username=self.user, password=self.password)

    def ejecutar_prueba_io(self):
        #Comando FIO: simula escritura/lectura aleatoria de 100MB durante 10 segundos
        comando = (
            "fio --name=test_ibm --ioengine=libaio --rw=randrw --bs=4k "
            "--size=100M --numjobs=1 --time_based --runtime=10 --group_reporting"
        )
        print("Iniciando prueba de estrés I/O en Fedora...")
        stdin, stdout, stderr = self.client.exec_command(comando)

        #Capturamos la salida de la consola
        salida = stdout.read().decode()
        errores = stderr.read().decode()

        if errores:
            print(f'ALERTA DE ERROR: {errores}')
        return salida    
    
    def desconectar(self):
        self.client.close()
        print("Conexión cerrada.")

#Ejecución

tester = StorageNodeTester("192.168.1.210", "valentinrodriguez", "31254664Vale.12")
tester.conectar()
resultado = tester.ejecutar_prueba_io()

print("\n-- REPORTE DE RENDIMIENTO ---")
print(resultado)
tester.desconectar()
"""
import json
import paramiko


class StorageNodeTester:
    def __init__(self, ip, user, password):
        self.ip = ip
        self.user = user
        self.password = password

        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(
            paramiko.AutoAddPolicy()
        )

    def conectar(self):
        print(f"Conectando al equipo de almacenamiento {self.ip}...")
        self.client.connect(
            self.ip,
            username=self.user,
            password=self.password
        )

    def ejecutar_prueba_io(self):
        comando = (
            "fio "
            "--name=test_ibm "
            "--ioengine=libaio "
            "--rw=randrw "
            "--bs=4k "
            "--size=500M "
            "--numjobs=1 "
            "--time_based "
            "--runtime=10 "
            "--group_reporting "
            "--output-format=json"
        )

        print("Iniciando prueba de estrés I/O en modo JSON...")

        stdin, stdout, stderr = self.client.exec_command(comando)

        salida_raw = stdout.read().decode()
        errores = stderr.read().decode()

        if errores:
            print(f"ALERTA DE ERROR: {errores}")

        try:
            datos_json = json.loads(salida_raw)
            return datos_json

        except json.JSONDecodeError:
            print("ERROR: No se pudo convertir la salida a JSON.")
            print(salida_raw)
            return None

    def evaluar_resultados(self, datos, iops_minimos=2000):
        print("\nEvaluando resultados de la prueba I/O...")

        if not datos:
            print("VEREDICTO: FAIL (No se recibieron datos de prueba)")
            return

        try:
            trabajo = datos["jobs"][0]

            codigo_error = trabajo["error"]

            iops_lectura = round(
                trabajo["read"]["iops"],
                2
            )

            iops_escritura = round(
                trabajo["write"]["iops"],
                2
            )

            latencia_lectura = round(
                trabajo["read"]["lat_ns"]["mean"] / 1000,
                2
            )

            print(f"Errores de I/O: {codigo_error}")
            print(f"IOPS lectura: {iops_lectura}")
            print(f"IOPS escritura: {iops_escritura}")
            print(
                f"Latencia promedio lectura: "
                f"{latencia_lectura} µs"
            )

            if codigo_error == 0 and iops_lectura >= iops_minimos:
                print(
                    "VEREDICTO: PASS "
                    "(Los resultados cumplen los requisitos)"
                )
            else:
                print(
                    "VEREDICTO: FAIL "
                    "(Los resultados NO cumplen los requisitos)"
                )

        except (KeyError, IndexError) as e:
            print(f"ERROR al procesar los resultados: {e}")

    def desconectar(self):
        self.client.close()
        print("Conexión cerrada.")


# EJECUCIÓN

tester = StorageNodeTester(
    "192.168.1.210",
    "valentinrodriguez",
    "31254664Vale.12"
)

tester.conectar()

resultados_dic = tester.ejecutar_prueba_io()

tester.evaluar_resultados(
    resultados_dic,
    iops_minimos=2000
)

tester.desconectar()