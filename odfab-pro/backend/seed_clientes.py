"""
Script de carga inicial — importa los 266 clientes del ODFAB_BASE.xlsm
Ejecutar UNA VEZ: python seed_clientes.py

También importa el historial de OFs del sheet REGISTRO.
"""
import sys
from models.database import init_db, SessionLocal, Cliente, OrdenFabricacion

# ── Datos extraídos del ODFAB_BASE.xlsm ──────────────────────────────────
CLIENTES_DATA = [
    (101,"&NG COMPANY S.A","SR. CARLOS DAVID ORTEGA","4220967","CLL 23 G Nº 109 - 44","BOGOTÁ","MAIRA FORERO","CR","26","REGULAR","RECIBIDO"),
    (102,"A PUNTO SAS","ING MICHAELL","","","BOGOTÁ","LUCIA AVILA","HR","22","IRREGULAR","SUMINIST."),
    (103,"ACONAIRES","ROBERT MARTINEZ","","","BOGOTÁ","MIGUEL AVILA","GALVANIZADO","20","",""),
    (104,"ACONDESA SA","RODRIGO AGUDELO","","CRS 123 N 15 A 51","BOGOTÁ","","INOX 304 #4","18","",""),
    (105,"ALFONSO BRAVO","","","","","JOSE LUIS AVILA","INOX 304 2B","16","",""),
    (106,"ALL PLAST SAS","WILLIAM","313627191","CL 23B 103A LA CABAÑA FONTIBON","BOGOTÁ","","INOX 430","14","",""),
    (107,"ANDES ASCENSORES Y COMPONENTES SAS","ING. JORGE SANDOVAL","3132921557","CALLE 80 No 76-51 LC 7","BOGOTÁ","","ALUMINIO","12","",""),
    (108,"ANDRES QUINTANILLA","-","","","BOGOTÁ","","HR ALFAJOR",'1/8"',"",""),
    (109,"ANDRES SANTA","","","","BOGOTÁ","","INOX ALFAJ. 2B",'3/16"',"",""),
    (110,"APONTE PROYECTOS DE INGENIERIA SAS","SR. DANIEL ALBA","3224264331","CR 80 C B 49","BOGOTÁ","","ALUM. ALFAJ.",'1/4"',"",""),
    (111,"ARME S.A","ELMER MUÑOZ","","Cra. 116 #19 A-60","GUANAJUATO","","POLICARBONATO",'3/8"',"",""),
    (112,"ASADERO LA 22","Julio","3103030772","","BOGOTÁ","","","",'1/2"',""),
    (113,"ASCENMETALICAS CUERVO LTDA","SR. RICARDO CUERVO","2696290","CRA 26 Nº 22 C - 29","BOGOTÁ","","","0.75","",""),
    (114,"ASCENSORES GRAM ISUZU S.A.S","SR. CARLOS CORREA","6049720","CRA 67 A Nº 9 A 87","BOGOTÁ","","","","",""),
    (115,"ASCENSORES ROLIER","ING. EDWIN GOMEZ","","","","","","","",""),
    (116,"BAMSA BENEFICIADORA DE ALAMBRE Y METALES","","","MEXICO","BOGOTÁ","","","","",""),
    (117,"BATERIAS FORERO","","","","BOGOTÁ","","","","",""),
    (118,"C & S INGENIERIA LTDA","ING. HECTOR","7046107","CRA 97 No. 23 G - 17","CALI","","","","",""),
    (119,"C & S INGENIERIA LTDA (2)","ING. ASDRUAL","7046107","CRA 97 No. 23 G - 17","BOGOTÁ","","","","",""),
    (120,"CAMILO MAZO","-","","","BOGOTA","","","","",""),
    (121,"CAPITAL ASCENSORES S.A.S","SR. JHON ALVAREZ","2525436","CALLE 80 # 76 - 51","BOGOTÁ","","","","",""),
    (122,"CARLOS DURAN","","","","BOGOTÁ","","","","",""),
    (123,"CARLOS QUINTERO","CARLOS QUINTERO","","","BOGOTA","","","","",""),
    (124,"CARNES FRIAS LOS SAUCES","SR. MIGUEL GUTIERREZ","","","BOGOTÁ","","","","",""),
    (125,"CAROLINA MENA","-","","","BOGOTÁ","","","","",""),
    (126,"CARROSERIA BENFOR","RAUL CORDOBA","","Carrera 13A No. 8A - 90","BOGOTÁ","","","","",""),
    (127,"CHORILLANO","DIEGO PATIÑO","","","BOGOTÁ","","","","",""),
    (128,"CIENCIA Y SOLUCIONES S.A.S","GUILLERMO","9293658","CL 22 I 111S 17 BRR ATAHUALPA","BOGOTÁ","","","","",""),
    (129,"COBRES DE COLOMBIA LTDA","","6654828","Cra 40 No 11 33 Urban Ocopi","NOBSA","","","","",""),
    (130,"COLCAMP LTDA","SRA. NAYIBER PINTO","4332557","Trv. 112 B BIS A 64 - 55 VILLA GLADYS","BOGOTÁ","","","","",""),
    (131,"COLOMBIA CONSTRUCCIONES Y DISEÑOS S.A.S","SR. EDGAR RODRIGUEZ","3178345540","CRA 116 19 A 50 BG 8","BOGOTÁ","","","","",""),
    (132,"COLSE","SAUL GARZON","3103041682","","","","","","",""),
    (133,"COMERCIALIZADORA BECOR S.A","","2350234","Cra 25 No 50-64","BOGOTÁ","","","","",""),
    (134,"COMERCIALIZADORA PRODES","","416 58 31","Cra. 77C No.52A-75 Santa Cecilia","BOGOTÁ","","","","",""),
    (135,"COMESTIBLES RICOS","ING. CARLOS HUGO CARRILLO","","","BOGOTÁ","","","","",""),
    (136,"COMESTIBLES RICOS SOCIEDAD ANONIMA","MOISES PEÑA","(601) 4134155","CL 17 D 116 15 BRR FONTIBON BOHIOS","BOGOTÁ","","","","",""),
    (137,"CONSTRUCCIONES HERIAL INGENIEROS LTDA","SRA. ANGELICA HUERTAS","4184756","CLL 25 G 96 A - 01","BOGOTÁ","","","","",""),
    (138,"CONSTRUSHELL INGENIERIA","","3577979","CLLE 75 #84-66","BOGOTÁ","","","","",""),
    (139,"CR METALMECANICA E INGENIERIA","","3225831124","","BOGOTA","","","","",""),
    (140,"DAGOBERTO RODRIGUEZ","-","4188791","CALL 17 # 96 G -45","BOGOTÁ","","","","",""),
    (141,"DANIEL RICO","","","","BOGOTÁ","","","","",""),
    (142,"DIEGO AGUDELO","-","","","BOGOTÁ","","","","",""),
    (143,"DIEGO PATIÑO","","","","BOGOTÁ","","","","",""),
    (144,"DISEÑO Y PROYECCION S.A.S","SR. JOSE LUIS OLIVOS","2672103","CRA 96 B Nº 17 - 09","BOGOTÁ","","","","",""),
    (145,"DISOPROMOIN SAS","CARLOS BARRETO","4537434","CRA 78 A # 42B - 10 SUR PISO 1","","","","","",""),
    (146,"DOBLA Y MAK LTDA","MIGUEL ANGEL GARAVITO","4184433","CRA. 17 N° 100 -23","BOGOTÁ","","","","",""),
    (147,"DROP CENTER","ING JHON WILCHES","","","BOGOTÁ","","","","",""),
    (148,"E.G.C. SOLUTIONS LTDA","ING. JOSE PARRA","7046518","CRA 70 Nº 74 C 30","","","","","",""),
    (149,"EDGAR VILLAR","SR. EDGAR VILLAR","","","","","","","",""),
    (150,"ELECTRO MONTAJES EVS EU","ING EVER VILLALOBOS","4674703","CL 23 G 100 - 10","BOGOTÁ","","","","",""),
    (151,"ELEVADORES B.M","SR. YAMITH MURCIA","8107419","CALLE 72 Nº 66 - 28","BOGOTÁ","","","","",""),
    (152,"ESLINGAS DE COLOMBIA","MIGUEL ANGEL AVILA","3105720872","CL 3 25 A 71","","","","","",""),
    (153,"F.T.C. ENERGY GROUP S.A","SR. DANIEL HERNANDEZ","7459090","CLL 23 Nº 116 - 31","BOGOTÁ","","","","",""),
    (154,"FERNANDO CUBIDES","MIGUEL GUTIERREZ","","","BOGOTÁ","","","","",""),
    (155,"FERRE STEEL","","","","BOGOTÁ","","","","",""),
    (156,"FERREINGENIERA JM LTDA","ING. JUAN PABLO GARAVITO","4154939","CRA 118 Nº 17 C 03","BOGOTÁ","","","","",""),
    (157,"FERRENONTES Y CIA LTDA","","3751175","Calle 13 No.26-19","BOGOTÁ","","","","",""),
    (158,"FERRETERIA IMPERIAL","","","","BOGOTÁ","","","","",""),
    (159,"FERRETERIA SOMMER LTDA","","2479291","CRA.24 No.12-81","BOGOTÁ","","","","",""),
    (160,"FRANGAL LTDA","SR. ARTURO GOMEZ","2041206","AV 68 Nº 38 H 11 SUR","BOGOTÁ","","","","",""),
    (161,"FURTECO","EFRAIN LARA","","","BOGOTÁ","","","","",""),
    (163,"GERMAN GARZON","","","","","","","","",""),
    (164,"GRUNE WELL","MIGUEL SANCHEZ","","","BOGOTÁ","","","","",""),
    (165,"HENZ & ASOCIADOS CONSULTORES SAS","Rodrigo Triviño","(601) 9096444","CR 97 23 18","BOGOTÁ","","","","",""),
    (166,"HUMBERTO CHILA","","","","BOGOTÁ","","","","",""),
    (167,"I+D FABRIACRYLICOS LTDA","LAURA ZULUAGA","","CALLE 2 N° 14-20","BOGOTÁ","","","","",""),
    (168,"INDIMON S.A.S","SR. ARTURO DIAZ","4040875","CRA 96 G No. 161-39","BOGOTÁ","","","","",""),
    (169,"INDOMAG","","","","BOGOTÁ","","","","",""),
    (170,"INDUSTRIA CARROSERA DE VANES Y SERVICIOS","SANDRA","","","BOGOTÁ","","","","",""),
    (171,"INDUSTRIA METAL MECANICA Y DISEÑO","ING. FERNANDO CUBIDES","","","BOGOTÁ","","","","",""),
    (172,"INDUSTRIAS IVOR SA CASA INGLESA","ING. CARLOS ANDRES PEREZ TORO","4227700","CRA. 126 A N° 17-50","BOGOTÁ","","","","",""),
    (173,"INDUSTRIAS MENBEL LTDA","","406 90 90","Cra 67 No 4B-45","BOGOTÁ","","","","",""),
    (174,"INDUSTRIAS METALICAS HM","HUMBERTO MORA","","","","","","","",""),
    (175,"INDUSTRIAS ROD S.A.S","SRA. ELIANA RAMIREZ","8772060","AUTOPISTA MEDELLIN KILOMETRO 12","BOGOTÁ","","","","",""),
    (176,"INDUSTRIAS T&S LTDA","ING FLORENTINO TRIVIÑO","3680015","CALLE 24 C # 25-65","","","","","",""),
    (177,"INGENIERIA METALICA S O S","ALEXANDRA","","","","","","","",""),
    (179,"INGENIERIA METALURGICA G3 E.U","SR. GUILLERMO GUERRERO","2671026","CLL 22 Nº 108 - 34","BOGOTA","","","","",""),
    (180,"INGENIERIA TERMOESTABLE LTDA","","433 08 83","Calle 69C No.105F-94","BOGOTÁ","","","","",""),
    (181,"INGENIERIA Y SERVICIOS FG SAS","DIANA","","","BOGOTA","","","","",""),
    (182,"INGENIERIA INOVACIÓN Y PROYECTOS INDUSTRIALES","EDWIN GOMEZ","","","BOGOTÁ","","","","",""),
    (183,"INSIMEC","ING DAVID OCAMPO","","","BOGOTÁ","","","","",""),
    (184,"JAIME MARTINEZ","-","3484872","CALL 57 # 27-04","BOGOTÁ","","","","",""),
    (185,"JEYSON HURTADO","JEYSON HURTADO","","","BOGOTÁ","","","","",""),
    (186,"JHOAN VARON","","","","BOGOTÁ","","","","",""),
    (187,"JHON ALVAREZ","-","2525436","CALLE 80 # 76 - 51","BOGOTÁ","","","","",""),
    (188,"JUAN PABLO NARANJO","-","","","BOGOTÁ","","","","",""),
    (189,"KEVIN RODRIGUEZ","","","","BOGOTÁ","","","","",""),
    (190,"K-TECNOL","ING MIGUEL","","","BOGOTÁ","","","","",""),
    (191,"LA CAMPANA","","","","BOGOTÁ","","","","",""),
    (192,"LATINOAMERICANA DE CORRUGADOS","","743 40 00","Calle 22D No.120-19","","","","","",""),
    (193,"LEGRAND COLOMBIA S.A","MARITZA ARCE","4376730","CALLE 65A No 93-91","","","","","",""),
    (194,"MADISER OLA LTDA","MANUEL GOMEZ","3108590540","","BOGOTÁ","","","","",""),
    (195,"MAKABLE E.U","SR. HECTOR VILLATE","4743548","CLL 74 A Nº 100 A 22","BOGOTÁ","","","","",""),
    (196,"MANDRAKE COMPANY SAS","ANDREA","3147760143","AV CLL 22 109 A 27","BOGOTÁ","","","","",""),
    (197,"MANTENIMIENTO DE ELEVADORES & CIA. LTDA","ING. HECTOR A. BLANO","2833549","CALLE 16 A N*13-66","BOGOTÁ","","","","",""),
    (198,"MANTENIMIENTOS INDUSTRIALES J.C S.A.S","","","","BOGOTÁ","","","","",""),
    (199,"MARKA DISEÑO Y PRODUCCION S A S","SR. GUILLERMO SANDOVAL","3212207594","AUT MEDELLIN KM 7","BOGOTÁ","","","","",""),
    (200,"MATRIMOL LTDA","","672 43 24","Cra 20 No 166-24","BOGOTÁ","","","","",""),
    (201,"MECADISCOL","JULY MANCIPE","","","MEDELLIN","","","","",""),
    (202,"MECANELECTRO S.A","SRA. MONICA PORRAS","6270166","CLL 127 D Nº 45 - 81","","","","","",""),
    (203,"MECATECNICA INDUSTRIAL RICAP LTDA","","2473726","CALLE 5 A # 21 - 24","","","","","",""),
    (204,"MEGAMONTAJES INDUSTRIALES LTDA","MAIRA ROSADO","492 91 07","CALLE 17 C BIS Nº 110 - 32","BOGOTÁ","","","","",""),
    (205,"MEGAMONTAJES INDUSTRIALES LTDA (2)","ERIKA PINEDA","492 91 07","CALLE 17 C BIS Nº 110 - 32","BOGOTÁ","","","","",""),
    (206,"MELEXA S.A","","5874400","Cll 10 No 29-31","BOGOTÁ","","","","",""),
    (207,"METALICAS DH","SR. WILLIAM DIAZ","2673177","CRA 106 Nº 18 - 30","BOGOTÁ","","","","",""),
    (210,"MICRONOTORES LTDA","SRA. CARMEN ELISA TORRES","2313160","CRA 53 No. 70-23","BOGOTÁ","","","","",""),
    (211,"MOBEL INDUSTRIA","DIANA BECERRA","","","BOGOTÁ","","","","",""),
    (212,"MONCOL LTDA","SR MARNOVER RUBIANO","2674624","CALLE 18 A 128 - 11","BOGOTÁ","","","","",""),
    (213,"NICOLEAN HNOS LTDA","ING. ANA BEATRIZ MORA","2984478","CRA 103 Nº 22 - 56","BOGOTA","","","","",""),
    (215,"PAGOMA S.A","","369 70 00","TRANSV. 39 # 20 A - 25","BOGOTÁ","","","","",""),
    (216,"PINTUCO COLOMBIA S.A","","269 36 66","","BOGOTÁ","","","","",""),
    (217,"POLIMET","ANDRES SANTA","","AV CL 61 SUR 20 D 60","BOGOTÁ","","","","",""),
    (218,"PRESS-APLIQUE LTDA","","4349436","Calle 64 No 113 A - 80","","","","","",""),
    (219,"PROCESS AND WORKS","ING. ANDRES MAURICIO SANCHEZ","","CLL 79 BIS Nº 61 - 43","BOGOTÁ","","","","",""),
    (220,"PRODESING","ING. ROBINSON SILVA","4884654","Cl. 17c #114 A 50 BG 1","BOGOTÁ","","","","",""),
    (222,"PROINMET DE COLOMBIA","ING. OSCAR ANDRADE","","CL 23 H BIS 106 66","BOGOTÁ","","","","",""),
    (223,"PROVEEDORA INDUSTRIAL","ING. EDGAR CARREÑO","3114974231","Cl. 22j #105-50","BOGOTÁ","","","","",""),
    (224,"RICARDO MONTENEGRO","","","","BOGOTÁ","","","","",""),
    (225,"SALABER INGENIERIA","CESAR SALAS","","","BOGOTÁ","","","","",""),
    (226,"SARA MORENO","-","","","BOGOTÁ","","","","",""),
    (227,"SENSAPLAS DE COLOMBIA SAS","","2441812","Cra 24 No 22B -71","BOGOTÁ","","","","",""),
    (228,"STEEL FOREST COPR","ING. JOSE LUIS MORENO","","","BOGOTÁ","","","","",""),
    (229,"SUPERMOTOCAR SAS","ALEXANDER","3203242799","AV BOYACA 70 87","BOGOTÁ","","","","",""),
    (230,"T&T SERVICES SA","ING ANDRE CAMACHO","3142273924","CLL 22 D # 127 84 BD 17","BOGOTÁ","","","","",""),
    (231,"TAKMENTAL","CARLOS JOYA","","","BOGOTÁ","","","","",""),
    (232,"TALLER AGROINDUSTRIAL RICARDO LOPEZ","","7244165","Cll 72D No.38-49 Sur","BOGOTÁ","","","","",""),
    (233,"TECNOLOGIA ELECTRICA INTEGRADA","ING. NELSON MUÑOZ","","CRA 102 Nº 23 - 53","BOGOTÁ","","","","",""),
    (234,"TORNILLOS Y PARTES PLAZA","","2379600","Cra 25 No 13 - 77","BOGOTÁ","","","","",""),
    (235,"TOTAL OFFICE","ING. MAGNOLIA DUQUE","4941654","CRA 72 M Nº 35 A 09 SUR","BOGOTÁ","","","","",""),
    (236,"TRES ESES LTDA","","237 77 00","Carrera 22 17-41","BOGOTÁ","","","","",""),
    (237,"UNIVERSAL DE CAUCHOS HURTADOS","","3704571","CAR 29 N 10 - 25 / 37","BOGOTÁ","","","","",""),
    (238,"UYG INGENIERIA S.A","ING. JAIR BARCO","2635744","CLL 46 A Nº 82 - 5 BOD 15","BOGOTÁ","","","","",""),
    (239,"VAN&MUEBLES","SR. BENJAMIN RAMIREZ","2987329","Cl 46 A 100-89","BOGOTÁ","","","","",""),
    (240,"VERTICAL HSEQ SAS","SR. RICHARD BORDA","3012018","CALLE 14B # 119A-17","BOGOTÁ","","","","",""),
    (241,"VETANILLA","","","","BOGOTÁ","","","","",""),
    (242,"MARCO ANTONIO","MARCO ANTONIO","","","BOGOTÁ","","","","",""),
    (243,"BOREAS REFRIGERACION Y MANTENIMIENTO SAS","JHON MORALES","3163053293","CRA 4 - 89 C 62 SUR","BOGOTÁ","","","","",""),
    (244,"DESARROLLOS METALICOS Y MODULARES","GABRIEL AVILA","3163311245","CLL 20 B 102 60","BOGOTÁ","","","","",""),
    (245,"INGENIERIA MECANICA INTEGRAL SAS","JAVIER RIVEROS","3133413996","CRA 116 A 17 G 25","BOGOTÁ","","","","",""),
    (246,"SIBU CONSULTORIAS Y ASESORIAS SAS","GILIBERT SIATOBA","3057965162","CLL 193 8 27","BOGOTÁ","","","","",""),
    (247,"MAQUINARIA Y EMPAQUES LEONCRISTANCHO SAS","ISRAEL LEON","6012678796","CARRERA 108 19 74","BOGOTÁ","","","","",""),
    (248,"JHON GERENA","JHON GERENA","","","BOGOTÁ","","","","",""),
    (249,"DANIEL TORRES","DANIEL TORRES","","","BOGOTÁ","","","","",""),
    (250,"METALICAS MR","GEOVANY MUÑOZ","3174321184","Cl. 42G Sur #87 - 37","BOGOTÁ","","","","",""),
    (251,"MONTAJES INDUSTRIALES","","6043221375","CALLE 84 42 155","BOGOTÁ","","","","",""),
    (252,"DOBLADORA LA 17","WILSON","","","BOGOTÁ","","","","",""),
    (253,"JOSE HUMBERTO CHILA","HUMBERTO CHILA","3138720722","","BOGOTA","","","","",""),
    (254,"INGENIERIA APLICADA","ANDRES MORENO","901877545","","FUNZA","","","","",""),
    (255,"HERNANDEZ DEASING","NELSON HERNANDEZ","3007973030","","BOGOTA","","","","",""),
    (257,"CMM INGENIERIA","NICOLAS","","","BOGOTÁ","","","","",""),
    (258,"MERCAFAN","","","","BOGOTÁ","","","","",""),
    (259,"GLOBE AIR FUEL SAS","JEFERSON","3232837676","","BOGOTÁ","","","","",""),
    (260,"TECFAMOL SAS","ANDRES ROJAS RIVERA","","","BOGOTA","","","","",""),
    (261,"ASISTENCIA INDUSTRIAL LTDA","ROSA","","","BOGOTÁ","","","","",""),
    (262,"JOSE ARTURO HERRERA GIL","JOSE HERRERA","3143779139","CL 180 100 49 BRR FONTIBON","BOGOTÁ","","","","",""),
    (263,"CONTANATIC","JUAN CARLOS","","","BOGOTÁ","","","","",""),
    (264,"JONATHAN PAEZ","","","","BOGOTÁ","","","","",""),
    (265,"MIGUEL GUTIERREZ","MIGUEL GUTIERREZ","3168075268","","BOGOTÁ","","","","",""),
    (266,"INVERSIONES IMG76 SAS","GONZALO BEJARANO","313 4367362","","BOGOTÁ","","","","",""),
]

# Historial de OFs reales del REGISTRO
OF_HIST = {
    170: [4289,4288,4287,4284,4239,4222,4221,4212,4210,4203,4201],
    266: [4286], 204: [4285,4223], 265: [4237,4218],
    260: [4236,4206,4199], 256: [4235], 182: [4234],
    245: [4233,4225,4214,4205,4198], 118: [4232,4217,4207],
    110: [4231,4209,4204], 172: [4230,4208,4197],
    223: [4229,4216], 205: [4228,4219,4195],
    212: [4227,4193], 156: [4226,4215,4200],
    230: [4224,4220], 222: [4194], 101: [4196],
    220: [4211], 185: [4202],
}


def seed():
    print("Inicializando base de datos...")
    init_db()
    db = SessionLocal()

    # Cargar clientes
    cargados = 0
    for row in CLIENTES_DATA:
        cod, nom, atn, tel, dir_, ciudad, resp, mat, cal, est, proc = row
        if not db.query(Cliente).filter(Cliente.codigo == cod).first():
            db.add(Cliente(
                codigo=cod, nombre=nom, atencion=atn, telefono=tel,
                direccion=dir_, ciudad=ciudad, responsable=resp,
                material=mat, calibre=cal, estado_mat=est, procedencia=proc,
                es_nuevo=False, activo=True
            ))
            cargados += 1
    db.commit()
    print(f"✅ {cargados} clientes cargados ({len(CLIENTES_DATA)} total en archivo)")

    # Cargar historial de OFs (sin cotización asociada)
    of_cargadas = 0
    for cod_cliente, ofs in OF_HIST.items():
        cliente = db.query(Cliente).filter(Cliente.codigo == cod_cliente).first()
        if not cliente:
            continue
        for numero_of in ofs:
            if not db.query(OrdenFabricacion).filter(OrdenFabricacion.numero_of == numero_of).first():
                db.add(OrdenFabricacion(
                    numero_of=numero_of,
                    cliente_id=cliente.id,
                    proyecto=f"{cod_cliente}-hist",
                    responsable="MAIRA FORERO",
                    estado="ENTREGADA",
                    total=0,
                ))
                of_cargadas += 1
    db.commit()
    print(f"✅ {of_cargadas} OFs históricas cargadas")
    print(f"✅ Próxima OF disponible: {4290}")
    db.close()


if __name__ == "__main__":
    seed()
