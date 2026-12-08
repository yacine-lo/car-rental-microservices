package fr.mlsd.rentalservice;

import java.time.Instant;

/** Événement envoyé dans Redis à chaque action sur une location. */
public record RentalEvent(Type type, Long rentalId, String plateNumber, String customerName,
		int totalPrice, Instant timestamp) {

	public enum Type { RENTAL_CREATED, CAR_RETURNED }

	public static RentalEvent of(Type type, Rental rental) {
		return new RentalEvent(type, rental.getId(), rental.getPlateNumber(), rental.getCustomerName(),
				rental.getTotalPrice(), Instant.now());
	}
}
