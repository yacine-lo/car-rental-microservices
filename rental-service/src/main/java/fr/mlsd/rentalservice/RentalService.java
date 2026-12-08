package fr.mlsd.rentalservice;

import java.time.temporal.ChronoUnit;
import java.util.List;

import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

/** Logique métier des locations. */
@Service
public class RentalService {

	private final RentalRepository repository;
	private final CarClient carClient;
	private final RentalEventPublisher events;

	public RentalService(RentalRepository repository, CarClient carClient, RentalEventPublisher events) {
		this.repository = repository;
		this.carClient = carClient;
		this.events = events;
	}

	public List<Rental> findAll() {
		return repository.findAll();
	}

	public Rental find(Long id) {
		return repository.findById(id)
				.orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Rental not found"));
	}

	/** Crée une location : demande la voiture à car-service, calcule le prix, la marque louée. */
	public Rental create(RentalRequest request) {
		if (request.plateNumber() == null || request.customerName() == null
				|| request.beginDate() == null || request.endDate() == null
				|| request.endDate().isBefore(request.beginDate())) {
			throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid rental request");
		}
		CarClient.Car car = carClient.getCar(request.plateNumber());
		if (car.rented()) {
			throw new ResponseStatusException(HttpStatus.CONFLICT, "Car already rented");
		}
		long days = Math.max(1, ChronoUnit.DAYS.between(request.beginDate(), request.endDate()));
		int totalPrice = (int) days * car.price();

		carClient.rent(car.plateNumber(), request.beginDate().toString(), request.endDate().toString());
		Rental rental = repository.save(new Rental(car.plateNumber(), request.customerName(),
				request.beginDate(), request.endDate(), totalPrice));
		events.publish(RentalEvent.of(RentalEvent.Type.RENTAL_CREATED, rental));
		return rental;
	}

	/** Termine une location : rend la voiture dans car-service. */
	public Rental returnCar(Long id) {
		Rental rental = find(id);
		if (rental.getStatus() == Rental.Status.RETURNED) {
			throw new ResponseStatusException(HttpStatus.CONFLICT, "Rental already returned");
		}
		carClient.getBack(rental.getPlateNumber());
		rental.setStatus(Rental.Status.RETURNED);
		repository.save(rental);
		events.publish(RentalEvent.of(RentalEvent.Type.CAR_RETURNED, rental));
		return rental;
	}
}
