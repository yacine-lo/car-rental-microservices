package fr.mlsd.rentalservice;

import java.time.LocalDate;

import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.Id;

/** Une location : qui loue quelle voiture, quand, et pour combien. */
@Entity
public class Rental {

	public enum Status { ACTIVE, RETURNED }

	@Id
	@GeneratedValue
	private Long id;
	private String plateNumber;
	private String customerName;
	private LocalDate beginDate;
	private LocalDate endDate;
	private int totalPrice;

	@Enumerated(EnumType.STRING)
	private Status status;

	protected Rental() {
	}

	public Rental(String plateNumber, String customerName, LocalDate beginDate, LocalDate endDate, int totalPrice) {
		this.plateNumber = plateNumber;
		this.customerName = customerName;
		this.beginDate = beginDate;
		this.endDate = endDate;
		this.totalPrice = totalPrice;
		this.status = Status.ACTIVE;
	}

	public Long getId() { return id; }
	public String getPlateNumber() { return plateNumber; }
	public String getCustomerName() { return customerName; }
	public LocalDate getBeginDate() { return beginDate; }
	public LocalDate getEndDate() { return endDate; }
	public int getTotalPrice() { return totalPrice; }
	public Status getStatus() { return status; }
	public void setStatus(Status status) { this.status = status; }
}
