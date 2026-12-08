package fr.mlsd.notificationservice;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import tools.jackson.databind.json.JsonMapper;

/** Transforme un événement JSON en notification lisible et l'enregistre. */
@Service
public class NotificationService {

	private static final Logger log = LoggerFactory.getLogger(NotificationService.class);

	private final NotificationRepository repository;
	private final JsonMapper json;

	public NotificationService(NotificationRepository repository, JsonMapper json) {
		this.repository = repository;
		this.json = json;
	}

	public Notification handle(String rawEvent) {
		RentalEvent event = json.readValue(rawEvent, RentalEvent.class);
		String message = switch (event.type()) {
			case "RENTAL_CREATED" -> "Bonjour %s, votre location n°%d de la voiture %s est confirmée (total %d €)."
					.formatted(event.customerName(), event.rentalId(), event.plateNumber(), event.totalPrice());
			case "CAR_RETURNED" -> "Merci %s, la voiture %s a bien été rendue (location n°%d)."
					.formatted(event.customerName(), event.plateNumber(), event.rentalId());
			default -> "Événement inconnu : " + event.type();
		};
		log.info("Notification : {}", message);
		return repository.save(new Notification(event, message));
	}
}
