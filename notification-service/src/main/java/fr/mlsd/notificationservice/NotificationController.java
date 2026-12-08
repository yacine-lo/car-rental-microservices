package fr.mlsd.notificationservice;

import java.util.List;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/notifications")
public class NotificationController {

	private final NotificationRepository repository;

	public NotificationController(NotificationRepository repository) {
		this.repository = repository;
	}

	/** GET /notifications : historique, du plus récent au plus ancien. */
	@GetMapping
	public List<Notification> all() {
		return repository.findAllByOrderByIdDesc();
	}
}
