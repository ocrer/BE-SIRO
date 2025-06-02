from django_seeding import seeders
from django_seeding.seeder_registry import SeederRegistry
from .models import City, DocumentType, DocumentTypeForm, State, DocumentForm

""" @SeederRegistry.register
class CitySeeder(seeders.ModelSeeder):
    id = 'CitySeeder'
    priopity = 3
    model = City
    data = [
        {
            'departamento': 'Alta Verapaz'
        },
        {
            'departamento': 'Baja Verapaz'
        },
        {
            'departamento': 'Chimaltenango'
        },
        {
            'departamento': 'Chiquimula'
        },
        {
            'departamento': 'El Progreso'
        },
        {
            'departamento': 'Escuintla'
        },
        {
            'departamento': 'Guatemala'
        },
        {
            'departamento': 'Huehuetenango'
        },
        {
            'departamento': 'Izabal'
        },
        {
            'departamento': 'Jalapa'
        },
        {
            'departamento': 'Jutiapa'
        },
        {
            'departamento': 'Petén'
        },
        {
            'departamento': 'Quetzaltenango'
        },
        {
            'departamento': 'Quiché'
        },
        {
            'departamento': 'Retalhuleu'
        },
        {
            'departamento': 'Sacatepéquez'
        },
        {
            'departamento': 'San Marcos'
        },
        {
            'departamento': 'Santa Rosa'
        },
        {
            'departamento': 'Sololá'
        },
        {
            'departamento': 'Suchitepéquez'
        },
        {
            'departamento': 'Totonicapán'
        },
        {
            'departamento': 'Zacapa'
        },
    ]

@SeederRegistry.register
class StateSeeder(seeders.ModelSeeder):
    id = 'StateSeeder'    
    priority = 7
    model = State
    data = [
        {
            'municipio': 'Chahal',
            'city_id': 1
        }
    ]

@SeederRegistry.register
class DocumentFormsSeeder(seeders.ModelSeeder):
    id = 'DocumentFormsSeeder'
    priopity = 5
    model = DocumentForm
    data = [
        {
            'document_form' : 'Primera Solicitud'            
        },
        {
            'document_form' : 'Prórroga'            
        },
        {
            'document_form' : 'Cesión de Derechos'            
        },
        {
            'document_form' : 'Sucesión por causa de muerte'            
        }
    ]
 """
@SeederRegistry.register
class CustomSeeder(seeders.Seeder):
    id = 'CustomSeeder'
    priopity = 8
    
    def seed(self):
        #department1 = City.objects.create(content='Alta Verapaz')


        form1 = DocumentForm.objects.create(document_form='Primera Solicitud')
        form2 = DocumentForm.objects.create(document_form='Prórroga')
        form3 = DocumentForm.objects.create(document_form='Cesión de Derechos')
        form4 = DocumentForm.objects.create(document_form='Sucesión por causa de muerte')

        document1 = DocumentType.objects.create(document_type='Documento Personal de Identificación')
        document2 = DocumentType.objects.create(document_type='Pasaporte')
        document3 = DocumentType.objects.create(document_type='Recibo de Servicios')
        document4 = DocumentType.objects.create(document_type='Plano de Localización')
        document5 = DocumentType.objects.create(document_type='Perfil Técnico')
        document6 = DocumentType.objects.create(document_type='Perfil Económico')
        
        document_form1 = DocumentTypeForm.objects.create(document_form_id=form1, document_type_id=document1)

@SeederRegistry.register
class EthnicGroupSeeder(seeders.ModelSeeder):
    id = 'CitySeeder'
    priopity = 3
    model = City
    data = [
        {
            'ethnic' : 'Achi'
        },
        {
            'ethnic' : 'Akateca'
        },
        {
            'ethnic' : 'Awakateka'
        },
        {
            'ethnic' : 'Chalchiteca'
        },
        {
            'ethnic' : "Ch'ort'"
        },
        {
            'ethnic' : 'Chuj'
        },
        {
            'ethnic' : 'Español'
        },
        {
            'ethnic' : 'Garifuna'
        },
        {
            'ethnic' : 'Itza'
        },
        {
            'ethnic' : 'Ixil'
        },
        {
            'ethnic' : 'akalteca (polpi)'
        },
        {
            'ethnic' : 'Kapchiquel'
        },
        {
            'ethnic' : "K'iche'"
        },
        {
            'ethnic' : 'Man'
        },
        {
            'ethnic' : 'Mopán'
        },
        {
            'ethnic' : 'Porman'
        },
        {
            'ethnic' : 'Poqochi'
        },
        {
            'ethnic' : "Q'anjob'al"
        },
        {
            'ethnic' : "Q'eqchi'"
        },
        {
            'ethnic' : 'Sakapulteka'
        },
        {
            'ethnic' : 'Sipakapense'
        },
        {
            'ethnic' : 'Tektiteka'
        },
        {
            'ethnic' : "Tz'utujil"
        },
        {
            'ethnic' : 'Uspanteka'
        },
        {
            'ethnic' : 'Xinka'
        },
        {
            'ethnic' : 'Mestizo/Ladino'
        },
    ]
        