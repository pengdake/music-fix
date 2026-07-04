{{- define "music-fix.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- define "music-fix.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{- define "music-fix.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- define "music-fix.labels" -}}
helm.sh/chart: {{ include "music-fix.chart" . }}
{{ include "music-fix.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{- define "music-fix.selectorLabels" -}}
app.kubernetes.io/name: {{ include "music-fix.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{- define "music-fix.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "music-fix.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}

{{- define "music-fix.image" -}}
{{ .Values.image.registry }}/{{ .Values.image.repository }}:{{ default .Chart.AppVersion .Values.image.tag }}
{{- end }}

{{- define "music-fix.env" -}}
- name: ACOUSTID_API_KEY
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: acoustid-api-key
- name: AUTH_SECRET
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: auth-secret
- name: DB_USER
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: db-user
- name: DB_PASSWORD
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: db-password
- name: DB_NAME
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: db-name
- name: DB_WRITE_HOST
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: db-write-host
- name: DB_READ_HOST
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: db-read-host
- name: DB_PORT
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: db-port
- name: REDIS_PASSWORD
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: redis-password
- name: REDIS_SENTINEL_HOSTS
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: redis-sentinel-hosts
- name: REDIS_SENTINEL_MASTER_NAME
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: redis-sentinel-master-name
- name: CELERY_BROKER_URL
  valueFrom:
    secretKeyRef:
      name: {{ include "music-fix.fullname" . }}
      key: celery-broker-url
{{- end -}}
