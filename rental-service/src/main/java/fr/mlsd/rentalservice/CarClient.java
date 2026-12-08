package fr.mlsd.rentalservice;

/** Ce dont rental-service a besoin de car-service (appels REST). */
public interface CarClient {

	/** Voiture telle que renvoyée par car-service (seuls les champs utiles). */
	record Car(String plateNumber, String brand, int price, boolean rented) {
	}

	Car getCar(String plateNumber);

	void rent(String plateNumber, String begin, String end);

	void getBack(String plateNumber);
}
