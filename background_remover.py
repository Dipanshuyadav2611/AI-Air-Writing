# background_remover.py - Cinematic dark background with ghost person effect
import mediapipe as mp
import cv2
import numpy as np

class BackgroundRemover:
    def __init__(self, transparency=0.45):
        """
        transparency: how visible the person is over black bg
        0.2 = very ghost | 0.45 = balanced | 0.7 = mostly solid
        """
        print("Loading segmentation model...")
        self.mp_selfie   = mp.solutions.selfie_segmentation
        self.segmentor   = self.mp_selfie.SelfieSegmentation(model_selection=1)
        self.transparency = transparency
        print("Segmentation ready!")

    def remove_background(self, frame):
        rgb    = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.segmentor.process(rgb)
        mask   = result.segmentation_mask

        # Smooth mask edges so person cutout isn't harsh
        mask_blur = cv2.GaussianBlur(mask, (15, 15), 0)
        condition = mask_blur > 0.55

        black_bg     = np.zeros(frame.shape, dtype=np.uint8)
        ghost_person = cv2.addWeighted(frame, self.transparency,
                                       black_bg, 1 - self.transparency, 0)

        mask_3d = np.stack([condition] * 3, axis=-1)
        output  = np.where(mask_3d, ghost_person, black_bg)
        return output.astype(np.uint8)
