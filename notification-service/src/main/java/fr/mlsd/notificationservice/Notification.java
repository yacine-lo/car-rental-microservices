package fr.mlsd.notificationservice;

import java.time.Instant;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.Id;

/** Une notification enregistrée à partir d'un événement. */
@Entity
public class Notification {

	@Id
	@GeneratedValue
	private Long id;
	private String type;
	private Long rentalId;
	private String plateNumber;
	private String message;
	private Instant eventTime;
	private Instant receivedAt;

	protected Notification() {
	}

	public Notification(RentalEvent event, String message) {
		this.type = event.type();
		this.rentalId = event.rentalId();
		this.plateNumber = event.plateNumber();
		this.message = message;
		this.eventTime = event.timestamp();
		this.receivedAt = Instant.now();
	}

	public Long getId() { return id; }
	public String getType() { return type; }
	public Long getRentalId() { return rentalId; }
	public String getPlateNumber() { return plateNumber; }
	public String getMessage() { return message; }
	public Instant getEventTime() { return eventTime; }
	public Instant getReceivedAt() { return receivedAt; }
}
