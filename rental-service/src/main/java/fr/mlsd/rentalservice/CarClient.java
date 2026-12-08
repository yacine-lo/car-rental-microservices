package fr.mlsd.rentalservice;

public interface CarClient {

	record Car(String plateNumber, String brand, int price, boolean rented) {
	}

	Car getCar(String plateNumber);

	void rent(String plateNumber, String begin, String end);

	void getBack(String plateNumber);
}
