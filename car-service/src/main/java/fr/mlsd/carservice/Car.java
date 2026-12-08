package fr.mlsd.carservice;

import jakarta.persistence.Embedded;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;

@Entity
public class Car {

	@Id
	private String plateNumber;
	private String brand;
	private int price;
	private boolean rented;

	@Embedded
	private Dates dates;

	protected Car() {
	}

	public Car(String plateNumber, String brand, int price) {
		this.plateNumber = plateNumber;
		this.brand = brand;
		this.price = price;
	}

	public String getPlateNumber() { return plateNumber; }
	public void setPlateNumber(String plateNumber) { this.plateNumber = plateNumber; }

	public String getBrand() { return brand; }
	public void setBrand(String brand) { this.brand = brand; }

	public int getPrice() { return price; }
	public void setPrice(int price) { this.price = price; }

	public boolean isRented() { return rented; }
	public void setRented(boolean rented) { this.rented = rented; }

	public Dates getDates() { return dates; }
	public void setDates(Dates dates) { this.dates = dates; }
}
