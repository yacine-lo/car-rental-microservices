package fr.mlsd.carservice;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;

public interface CarRepository extends JpaRepository<Car, String> {

	List<Car> findByRentedFalse();
}
