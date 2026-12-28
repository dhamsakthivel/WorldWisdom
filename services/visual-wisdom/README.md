# Visual Wisdom Engine

This pipeline turns an approved teaching into a reviewed visual card.

1. Identify the central meaning.
2. Classify the teaching as a natural phenomenon, relationship, ethical principle, decision, story, or abstract idea.
3. Write a meaning-specific visual concept.
4. Write an original image prompt for a concrete scene.
5. Generate or attach a licensed image through a configurable provider.
6. Validate that the image communicates the teaching.
7. Save the reviewed asset.
8. Deliver the image with the card.

Providers are selected with environment variables. No API key is required for the pilot:

- `VISUAL_IMAGE_PROVIDER=local-file|openai-image|disabled`
- `VISUAL_VISION_PROVIDER=gemini-vision|disabled`
- `VISUAL_IMAGE_MODEL=gpt-image-2.5-sunburst` or `gpt-image-2.5-flare`

If a provider key is missing, the job stays queued. The app then uses a reviewed local asset, or a curated fallback that is labeled as not passage-specific.

```bash
PYTHONPATH=services/visual-wisdom python services/visual-wisdom/queue.py
```
