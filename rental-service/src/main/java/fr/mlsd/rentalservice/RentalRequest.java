package fr.mlsd.rentalservice;

import java.time.LocalDate;

public record RentalRequest(String plateNumber, String customerName, LocalDate beginDate, LocalDate endDate) {
}
