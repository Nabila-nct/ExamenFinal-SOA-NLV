package cursos.example.demo.controllers;

import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.http.HttpEntity;

@RestController
@RequestMapping("/api/soap")
@CrossOrigin(origins = "*")
public class SoapProxyController {
    
    private final RestTemplate restTemplate = new RestTemplate();
    private static final String SOAP_SERVICE_URL = "http://localhost:8008";

    @PostMapping("/registrar-alumno")
    public ResponseEntity<String> registrarAlumno(@RequestBody AlumnoRequest alumno) {
        try {
            String soapRequest = generarSOAPRegistro(alumno);
            
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.TEXT_XML);
            headers.set("SOAPAction", "");
            
            HttpEntity<String> entity = new HttpEntity<>(soapRequest, headers);
            
            ResponseEntity<String> response = restTemplate.postForEntity(
                SOAP_SERVICE_URL + "/ws",
                entity,
                String.class
            );
            
            return ResponseEntity.ok("✅ Alumno registrado exitosamente en SOAP");
        } catch (Exception e) {
            return ResponseEntity.status(500)
                .body("❌ Error al registrar en SOAP: " + e.getMessage());
        }
    }

    @DeleteMapping("/eliminar-alumno")
    public ResponseEntity<String> eliminarAlumno(@RequestBody MatriculaRequest request) {
        try {
            String soapRequest = generarSOAPEliminacion(request.getMatricula());
            
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_XML);
            headers.set("SOAPAction", "");
            
            ResponseEntity<String> response = restTemplate.postForEntity(
                SOAP_SERVICE_URL + "/ws",
                soapRequest,
                String.class
            );
            
            return ResponseEntity.ok("✅ Alumno eliminado exitosamente en SOAP");
        } catch (Exception e) {
            return ResponseEntity.status(500)
                .body("❌ Error al eliminar en SOAP: " + e.getMessage());
        }
    }

    private String generarSOAPRegistro(AlumnoRequest alumno) {
        return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>" +
               "<soap11env:Envelope xmlns:soap11env=\"http://schemas.xmlsoap.org/soap/envelope/\" xmlns:tns=\"uni.veracruzana.soap\">" +
               "<soap11env:Body>" +
               "<tns:registrar_alumno>" +
               "<xs:nombre xmlns:xs=\"uni.veracruzana.soap\">" + sanitize(alumno.getNombre()) + "</xs:nombre>" +
               "<xs:matricula xmlns:xs=\"uni.veracruzana.soap\">" + sanitize(alumno.getMatricula()) + "</xs:matricula>" +
               "</tns:registrar_alumno>" +
               "</soap11env:Body>" +
               "</soap11env:Envelope>";
    }

    private String generarSOAPEliminacion(String matricula) {
        return "<?xml version=\"1.0\" encoding=\"UTF-8\"?>" +
               "<soap11env:Envelope xmlns:soap11env=\"http://schemas.xmlsoap.org/soap/envelope/\" xmlns:tns=\"uni.veracruzana.soap\">" +
               "<soap11env:Body>" +
               "<tns:eliminar_alumnos>" +
               "<xs:lista_matriculas xmlns:xs=\"uni.veracruzana.soap\">" + sanitize(matricula) + "</xs:lista_matriculas>" +
               "</tns:eliminar_alumnos>" +
               "</soap11env:Body>" +
               "</soap11env:Envelope>";
    }

    private String sanitize(String value) {
        if (value == null) return "";
        return value.replaceAll("[<>&\"']", "");
    }

    // Clases internas para deserializar JSON
    public static class AlumnoRequest {
        private String nombre;
        private String matricula;

        public String getNombre() { return nombre; }
        public void setNombre(String nombre) { this.nombre = nombre; }
        
        public String getMatricula() { return matricula; }
        public void setMatricula(String matricula) { this.matricula = matricula; }
    }

    public static class MatriculaRequest {
        private String matricula;

        public String getMatricula() { return matricula; }
        public void setMatricula(String matricula) { this.matricula = matricula; }
    }
}
