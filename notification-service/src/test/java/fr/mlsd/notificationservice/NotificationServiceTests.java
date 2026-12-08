package fr.mlsd.notificationservice;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class NotificationServiceTests {

	@Autowired NotificationService service;
	@Autowired NotificationRepository repository;

	@Test
	void eventBecomesNotification() {
		String event = """
				{"type":"RENTAL_CREATED","rentalId":7,"plateNumber":"11AA22","customerName":"Yacine",
				 "totalPrice":500,"timestamp":"2026-12-08T14:00:00Z"}""";

		Notification n = service.handle(event);

		assertThat(n.getMessage()).contains("Yacine", "11AA22", "500");
		assertThat(repository.findAll()).hasSize(1);
	}
}
