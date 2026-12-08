package fr.mlsd.carservice;

import java.util.List;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/cars")
public class CarController {

	private final CarRepository repository;

	public CarController(CarRepository repository) {
		this.repository = repository;
	}

	/** GET /cars : toutes les voitures ; GET /cars?available=true : seulement les non louées. */
	@GetMapping
	public List<Car> listOfCars(@RequestParam(defaultValue = "false") boolean available) {
		return available ? repository.findByRentedFalse() : repository.findAll();
	}

	/** GET /cars/{plateNumber} : une voiture. */
	@GetMapping("/{plateNumber}")
	public Car aCar(@PathVariable String plateNumber) {
		return find(plateNumber);
	}

	/** POST /cars : ajouter une voiture au catalogue. */
	@PostMapping
	@ResponseStatus(HttpStatus.CREATED)
	public Car addCar(@RequestBody Car car) {
		if (repository.existsById(car.getPlateNumber())) {
			throw new ResponseStatusException(HttpStatus.CONFLICT, "Car already exists");
		}
		car.setRented(false);
		car.setDates(null);
		return repository.save(car);
	}

	/**
	 * PUT /cars/{plateNumber}?rent=true  + corps {"begin":"...","end":"..."} : louer
	 * PUT /cars/{plateNumber}?rent=false : rendre la voiture
	 */
	@PutMapping("/{plateNumber}")
	public Car rentOrGetBack(@PathVariable String plateNumber,
			@RequestParam boolean rent,
			@RequestBody(required = false) Dates dates) {
		Car car = find(plateNumber);
		if (rent) {
			if (car.isRented()) {
				throw new ResponseStatusException(HttpStatus.CONFLICT, "Car already rented");
			}
			car.setRented(true);
			car.setDates(dates);
		} else {
			car.setRented(false);
			car.setDates(null);
		}
		return repository.save(car);
	}

	private Car find(String plateNumber) {
		return repository.findById(plateNumber)
				.orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Car not found"));
	}
}
