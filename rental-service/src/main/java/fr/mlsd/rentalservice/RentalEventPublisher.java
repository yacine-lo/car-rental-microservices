package fr.mlsd.rentalservice;

public interface RentalEventPublisher {

	void publish(RentalEvent event);
}
