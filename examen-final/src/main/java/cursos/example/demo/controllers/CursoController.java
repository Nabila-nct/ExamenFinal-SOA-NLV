package cursos.example.demo.controllers;

import java.util.List;
import java.util.Optional;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import cursos.example.demo.models.CursoModel;
import cursos.example.demo.repositories.CursoRepository;

@RestController
@RequestMapping("/api/cursos")
@CrossOrigin(origins = "*")

public class CursoController {
    @Autowired
    private CursoRepository cursoRepository;

    @GetMapping
    public List<CursoModel> obtenerCursos() {
        return cursoRepository.findAll();
    }

    @GetMapping("/{id}")
    public CursoModel obtenerCurso(@PathVariable Long id) {
        return cursoRepository.findById(id)
            .orElseThrow(() -> new RuntimeException("Curso no encontrado"));
    }

    @PostMapping
    public CursoModel guardarCurso(@RequestBody CursoModel curso) {
        return cursoRepository.save(curso);
    }

    @PutMapping("/{id}")
    public CursoModel editarCurso(@PathVariable Long id, @RequestBody CursoModel cursoDetalles) {
        CursoModel curso = cursoRepository.findById(id)
            .orElseThrow(() -> new RuntimeException("Curso no encontrado"));
        
        curso.setNombre(cursoDetalles.getNombre());
        if (cursoDetalles.getFechaInicio() != null) {
            curso.setFechaInicio(cursoDetalles.getFechaInicio());
        }
        if (cursoDetalles.getDescripcion() != null) {
            curso.setDescripcion(cursoDetalles.getDescripcion());
        }
        if (cursoDetalles.getProfesor() != null) {
            curso.setProfesor(cursoDetalles.getProfesor());
        }
        
        return cursoRepository.save(curso);
    }

    @DeleteMapping("/{id}")
    public String eliminarCurso(@PathVariable Long id) {
        cursoRepository.deleteById(id);
        return "Curso eliminado correctamente";
    }

    @GetMapping("/buscar")
    public Optional<CursoModel> buscarPorNombre(@RequestParam String nombre) {
        return cursoRepository.findByNombre(nombre);
    }
}
