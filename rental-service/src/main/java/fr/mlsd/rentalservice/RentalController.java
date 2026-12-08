package fr.mlsd.rentalservice;

import java.util.List;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/rentals")
public class RentalController {

	private final RentalService service;

	public RentalController(RentalService service) {
		this.service = service;
	}

	/** GET /rentals : toutes les locations. */
	@GetMapping
	public List<Rental> all() {
		return service.findAll();
	}

	/** GET /rentals/{id} : une location. */
	@GetMapping("/{id}")
	public Rental one(@PathVariable Long id) {
		return service.find(id);
	}

	/** POST /rentals : louer une voiture. */
	@PostMapping
	@ResponseStatus(HttpStatus.CREATED)
	public Rental create(@RequestBody RentalRequest request) {
		return service.create(request);
	}

	/** PUT /rentals/{id}/return : rendre la voiture. */
	@PutMapping("/{id}/return")
	public Rental returnCar(@PathVariable Long id) {
		return service.returnCar(id);
	}
}
