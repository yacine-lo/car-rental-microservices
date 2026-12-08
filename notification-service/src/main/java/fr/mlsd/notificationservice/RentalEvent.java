package fr.mlsd.notificationservice;

import java.time.Instant;

public record RentalEvent(String type, Long rentalId, String plateNumber, String customerName,
		int totalPrice, Instant timestamp) {
}
