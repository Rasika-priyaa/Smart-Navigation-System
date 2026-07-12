import torch
import torch.nn as nn

class LSTMModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.lstm = nn.LSTM(4, 256, 3, batch_first=True, dropout=0.3)
        self.attention = nn.Linear(256,1)
        self.fc = nn.Sequential(
            nn.Linear(256,128),
            nn.ReLU(),
            nn.Linear(128,2)
        )

    def forward(self,x):
        out,_ = self.lstm(x)
        w = torch.softmax(self.attention(out),dim=1)
        context = (w*out).sum(dim=1)
        return self.fc(context)