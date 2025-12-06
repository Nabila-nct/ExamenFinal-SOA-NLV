package cursos.example.demo.repositories;

import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import cursos.example.demo.models.CursoModel;

public interface CursoRepository extends JpaRepository<CursoModel, Long> {
    Optional<CursoModel> findByNombre(String nombre);
}
