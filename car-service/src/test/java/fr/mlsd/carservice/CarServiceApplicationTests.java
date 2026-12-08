package fr.mlsd.carservice;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class CarServiceApplicationTests {

	@Autowired
	CarController controller;

	@Test
	void rentAndGetBack() {
		Car car = controller.rentOrGetBack("33BB44", true, new Dates("01/01/2027", "10/01/2027"));
		assertThat(car.isRented()).isTrue();
		assertThat(controller.listOfCars(true)).noneMatch(c -> c.getPlateNumber().equals("33BB44"));

		car = controller.rentOrGetBack("33BB44", false, null);
		assertThat(car.isRented()).isFalse();
	}
}
