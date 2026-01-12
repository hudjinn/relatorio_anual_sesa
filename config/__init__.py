#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Configurações do Sistema de Análise SESA
"""

# Re-export da configuração principal
from .settings import config, get_config

__all__ = ['config', 'get_config']