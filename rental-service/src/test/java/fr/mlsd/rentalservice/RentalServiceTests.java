package fr.mlsd.rentalservice;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.time.LocalDate;
import java.util.HashMap;
import java.util.Map;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Primary;
import org.springframework.web.server.ResponseStatusException;

/** Teste rental-service avec un faux car-service en mémoire. */
@SpringBootTest
class RentalServiceTests {

	static class FakeCarClient implements CarClient {
		final Map<String, Car> cars = new HashMap<>(Map.of("11AA22", new Car("11AA22", "Ferrari", 100, false)));

		public Car getCar(String plate) {
			Car car = cars.get(plate);
			if (car == null) throw new ResponseStatusException(org.springframework.http.HttpStatus.NOT_FOUND);
			return car;
		}
		public void rent(String plate, String begin, String end) {
			Car c = cars.get(plate);
			cars.put(plate, new Car(plate, c.brand(), c.price(), true));
		}
		public void getBack(String plate) {
			Car c = cars.get(plate);
			cars.put(plate, new Car(plate, c.brand(), c.price(), false));
		}
	}

	/** Faux émetteur : garde les événements en mémoire au lieu de Redis. */
	static class FakePublisher implements RentalEventPublisher {
		final java.util.List<RentalEvent> events = new java.util.ArrayList<>();
		public void publish(RentalEvent event) { events.add(event); }
	}

	@TestConfiguration
	static class Config {
		@Bean @Primary
		FakeCarClient fakeCarClient() { return new FakeCarClient(); }
		@Bean @Primary
		FakePublisher fakePublisher() { return new FakePublisher(); }
	}

	@Autowired RentalService service;
	@Autowired FakeCarClient cars;
	@Autowired FakePublisher publisher;

	@Test
	void rentComputesPriceThenReturn() {
		Rental rental = service.create(new RentalRequest("11AA22", "Yacine",
				LocalDate.of(2027, 1, 1), LocalDate.of(2027, 1, 5)));
		assertThat(rental.getTotalPrice()).isEqualTo(400);          // 4 jours x 100
		assertThat(cars.getCar("11AA22").rented()).isTrue();

		assertThatThrownBy(() -> service.create(new RentalRequest("11AA22", "Autre",
				LocalDate.of(2027, 2, 1), LocalDate.of(2027, 2, 2))))
				.isInstanceOf(ResponseStatusException.class);       // déjà louée

		assertThat(service.returnCar(rental.getId()).getStatus()).isEqualTo(Rental.Status.RETURNED);
		assertThat(cars.getCar("11AA22").rented()).isFalse();

		assertThat(publisher.events).extracting(RentalEvent::type)
				.containsExactly(RentalEvent.Type.RENTAL_CREATED, RentalEvent.Type.CAR_RETURNED);
	}
}
