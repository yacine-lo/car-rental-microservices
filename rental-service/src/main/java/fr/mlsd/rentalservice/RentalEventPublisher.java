package fr.mlsd.rentalservice;

/** Émetteur d'événements (implémenté avec Redis). */
public interface RentalEventPublisher {

	void publish(RentalEvent event);
}
