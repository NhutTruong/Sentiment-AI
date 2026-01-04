# File: src/models/bilstm.py

import torch
import torch.nn as nn
import torch.nn.functional as F
from transformers import AutoModel

class BiLSTMWithAttention(nn.Module):
    def __init__(
        self,
        model_name: str = "vinai/phobert-base",
        hidden_dim: int = 256,
        num_layers: int = 2,
        dropout: float = 0.3,
        num_labels: int = 2,
        freeze_emb: bool = False
    ):
        super().__init__()
        # 1) load PhoBERT và lấy embedding layer
        backbone = AutoModel.from_pretrained(model_name)
        self.embedding = backbone.embeddings.word_embeddings
        if freeze_emb:
            for p in self.embedding.parameters():
                p.requires_grad = False

        emb_dim = self.embedding.embedding_dim

        # 2) Bi-LSTM
        self.bilstm = nn.LSTM(
            input_size=emb_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if num_layers > 1 else 0.0
        )

        # 3) attention scoring layer
        self.attn_fc = nn.Linear(hidden_dim * 2, 1)

        # 4) dropout + final classifier
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(hidden_dim * 2, num_labels)

    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor = None,
        labels: torch.Tensor = None
    ) -> dict:
        """
        input_ids: [B, L]
        attention_mask: [B, L]
        labels (optional): [B]
        """
        # 1) embedding lookup
        embeddings = self.embedding(input_ids)                  # [B, L, D]

        # 2) Bi-LSTM (pack/unpack nếu có mask)
        if attention_mask is not None:
            lengths = attention_mask.sum(dim=1).cpu()
            packed = nn.utils.rnn.pack_padded_sequence(
                embeddings,
                lengths,
                batch_first=True,
                enforce_sorted=False
            )
            packed_out, _ = self.bilstm(packed)
            output, _ = nn.utils.rnn.pad_packed_sequence(packed_out, batch_first=True)
        else:
            output, _ = self.bilstm(embeddings)               # [B, L, 2*hidden_dim]

        # 3) attention: score từng token
        scores = self.attn_fc(output).squeeze(-1)      # [B, L_batch]
        if attention_mask is not None:
            seq_len = output.size(1)
            mask = attention_mask[:, :seq_len]        # cắt mask về [B, L_batch]
            scores = scores.masked_fill(mask == 0, float("-inf"))
        # 4) softmax và weighted sum
        weights = torch.softmax(scores, dim=1).unsqueeze(-1)   # [B, L_batch,1]
        context = torch.sum(output * weights, dim=1)           # [B, 2*hidden_dim]

        # 5) dropout + classifier
        context = self.dropout(context)
        logits = self.classifier(context)                      # [B, num_labels]

        # 6) compute loss if labels provided
        if labels is not None:
            loss = F.cross_entropy(logits, labels)
            return {"loss": loss, "logits": logits}

        return {"logits": logits}

