package fr.mlsd.carservice;

import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;

@SpringBootApplication
public class CarServiceApplication {

	public static void main(String[] args) {
		SpringApplication.run(CarServiceApplication.class, args);
	}

	/** Quelques voitures au démarrage pour avoir des données à afficher. */
	@Bean
	CommandLineRunner initData(CarRepository repository) {
		return args -> {
			if (repository.count() == 0) {
				repository.save(new Car("11AA22", "Ferrari", 100));
				repository.save(new Car("33BB44", "Peugeot", 40));
				repository.save(new Car("55CC66", "Renault", 35));
				repository.save(new Car("77DD88", "Tesla", 80));
			}
		};
	}
}
