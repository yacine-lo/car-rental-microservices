package fr.mlsd.rentalservice;

import java.time.LocalDate;

/** Corps du POST /rentals, ex. {"plateNumber":"11AA22","customerName":"Yacine","beginDate":"2027-01-01","endDate":"2027-01-05"} */
public record RentalRequest(String plateNumber, String customerName, LocalDate beginDate, LocalDate endDate) {
}
