package fr.mlsd.notificationservice;

import java.time.Instant;

/** Événement reçu de rental-service (même format JSON que côté émetteur). */
public record RentalEvent(String type, Long rentalId, String plateNumber, String customerName,
		int totalPrice, Instant timestamp) {
}
