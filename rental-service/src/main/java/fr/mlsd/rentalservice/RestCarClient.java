package fr.mlsd.rentalservice;

import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.HttpClientErrorException;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.server.ResponseStatusException;

/** Implémentation REST : appelle car-service en HTTP. */
@Component
public class RestCarClient implements CarClient {

	private final RestClient restClient;

	public RestCarClient(@Value("${car-service.url}") String carServiceUrl) {
		this.restClient = RestClient.create(carServiceUrl);
	}

	@Override
	public Car getCar(String plateNumber) {
		return call(() -> restClient.get()
				.uri("/cars/{plate}", plateNumber)
				.retrieve()
				.body(Car.class));
	}

	@Override
	public void rent(String plateNumber, String begin, String end) {
		call(() -> restClient.put()
				.uri("/cars/{plate}?rent=true", plateNumber)
				.contentType(MediaType.APPLICATION_JSON)
				.body(Map.of("begin", begin, "end", end))
				.retrieve()
				.toBodilessEntity());
	}

	@Override
	public void getBack(String plateNumber) {
		call(() -> restClient.put()
				.uri("/cars/{plate}?rent=false", plateNumber)
				.retrieve()
				.toBodilessEntity());
	}

	/** Traduit les erreurs de car-service en erreurs HTTP de rental-service. */
	private <T> T call(java.util.function.Supplier<T> request) {
		try {
			return request.get();
		} catch (HttpClientErrorException.NotFound e) {
			throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Car not found");
		} catch (HttpClientErrorException.Conflict e) {
			throw new ResponseStatusException(HttpStatus.CONFLICT, "Car already rented");
		} catch (RestClientException e) {
			throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE, "car-service unavailable");
		}
	}
}
