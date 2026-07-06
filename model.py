import torch
import torch.nn as nn
from torchvision.models import efficientnet_v2_m, EfficientNet_V2_M_Weights

# ============================
# SE Block
# ============================
class SEBlock(nn.Module):
    def __init__(self, channels, reduction=16):
        super().__init__()
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Sequential(
            nn.Linear(channels, channels // reduction),
            nn.ReLU(inplace=True),
            nn.Linear(channels // reduction, channels),
            nn.Sigmoid()
        )

    def forward(self, x):
        b, c, _, _ = x.size()
        y = self.pool(x).view(b, c)
        y = self.fc(y).view(b, c, 1, 1)
        return x * y.expand_as(x)

# ============================
# TransResGRU-SE Model
# ============================
class TransResGRUSE(nn.Module):
    def __init__(self, num_classes=3):
        super().__init__()

        base = efficientnet_v2_m(weights=EfficientNet_V2_M_Weights.DEFAULT)
        self.backbone = base.features

        self.se = SEBlock(1280)
        self.pool = nn.AdaptiveAvgPool2d((1, 1))

        self.bigru = nn.GRU(
            input_size=1280,
            hidden_size=256,
            batch_first=True,
            bidirectional=True
        )

        encoder_layer = nn.TransformerEncoderLayer(
            d_model=512,
            nhead=8,
            dim_feedforward=2048,
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(
            encoder_layer,
            num_layers=4
        )

        self.classifier = nn.Sequential(
            nn.Linear(512, 128),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(128, num_classes)
        )

    def forward(self, x):
        x = self.backbone(x)
        x = self.se(x)
        x = self.pool(x).squeeze(-1).squeeze(-1)
        x = x.unsqueeze(1)
        x, _ = self.bigru(x)
        x = self.transformer(x)
        return self.classifier(x[:, -1])
