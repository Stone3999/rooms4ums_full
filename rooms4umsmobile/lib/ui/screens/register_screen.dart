import 'package:material_ui/material_ui.dart';

import 'package:rooms4ums_mobile/core/services/api_service.dart';
import 'package:rooms4ums_mobile/core/theme/app_colors.dart';
import 'package:rooms4ums_mobile/core/utils/security_validators.dart';
import 'package:rooms4ums_mobile/ui/navigation/main_shell.dart';
import 'package:rooms4ums_mobile/ui/widgets/auth_form_scaffold.dart';

class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final _formKey = GlobalKey<FormState>();

  final _usernameController = TextEditingController();
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  final _confirmPasswordController = TextEditingController();
  final _birthDateController = TextEditingController();

  bool _isLoading = false;
  bool _obscurePassword = true;
  bool _obscureConfirmPassword = true;
  String _country = 'MX';
  String? _errorMessage;

  @override
  void dispose() {
    _usernameController.dispose();
    _emailController.dispose();
    _passwordController.dispose();
    _confirmPasswordController.dispose();
    _birthDateController.dispose();
    super.dispose();
  }

  Future<void> _pickBirthDate() async {
    final now = DateTime.now();
    final picked = await showDatePicker(
      context: context,
      initialDate: DateTime(now.year - 18, now.month, now.day),
      firstDate: DateTime(now.year - 100),
      lastDate: DateTime(now.year - 13),
      helpText: 'FECHA DE NACIMIENTO',
    );
    if (picked == null) return;
    _birthDateController.text =
        '${picked.year}-${picked.month.toString().padLeft(2, '0')}-${picked.day.toString().padLeft(2, '0')}';
  }

  Future<void> _handleRegister() async {
    if (!(_formKey.currentState?.validate() ?? false)) return;

    FocusScope.of(context).unfocus();
    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });

    final username = _usernameController.text.trim();
    final password = _passwordController.text;

    try {
      await ApiService.register(
        username: username,
        email: _emailController.text.trim(),
        password: password,
        birthDate: _birthDateController.text.trim(),
        country: _country,
      );

      // El registro no devuelve token, así que iniciamos sesión automáticamente.
      await ApiService.login(identifier: username, password: password);

      if (!mounted) return;
      Navigator.pushAndRemoveUntil(
        context,
        MaterialPageRoute(builder: (_) => const MainShell()),
        (route) => false,
      );
    } catch (e) {
      if (!mounted) return;
      setState(() => _errorMessage = e.toString().replaceFirst('Exception: ', ''));
    } finally {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  String? _validateEmail(String? value) => SecurityValidators.validateEmail(value);

  String? _validatePassword(String? value) => SecurityValidators.validateRegistrationPassword(value);

  @override
  Widget build(BuildContext context) {
    return AuthFormScaffold(
      appBarTitle: 'REGISTRO',
      title: 'NUEVO USUARIO',
      subtitle: 'CREA TU CUENTA EN ROOMS4UMS',
      formKey: _formKey,
      isLoading: _isLoading,
      errorMessage: _errorMessage,
      submitLabel: 'REGISTRARSE',
      submitIcon: Icons.person_add_alt,
      onSubmit: _handleRegister,
      fields: [
        TextFormField(
          controller: _usernameController,
          textInputAction: TextInputAction.next,
          autocorrect: false,
          maxLength: SecurityValidators.maxUsernameLength,
          decoration: const InputDecoration(labelText: 'USUARIO', counterText: ''),
          validator: SecurityValidators.validateUsername,
        ),
        TextFormField(
          controller: _emailController,
          keyboardType: TextInputType.emailAddress,
          textInputAction: TextInputAction.next,
          autocorrect: false,
          maxLength: SecurityValidators.maxEmailLength,
          decoration: const InputDecoration(labelText: 'CORREO ELECTRÓNICO', counterText: ''),
          validator: _validateEmail,
        ),
        TextFormField(
          controller: _passwordController,
          obscureText: _obscurePassword,
          textInputAction: TextInputAction.next,
          maxLength: SecurityValidators.maxPasswordLength,
          decoration: InputDecoration(
            labelText: 'CONTRASEÑA',
            counterText: '',
            suffixIcon: IconButton(
              icon: Icon(_obscurePassword ? Icons.visibility : Icons.visibility_off, size: 18),
              color: AppColors.textSecondary,
              onPressed: () => setState(() => _obscurePassword = !_obscurePassword),
            ),
          ),
          validator: _validatePassword,
        ),
        TextFormField(
          controller: _confirmPasswordController,
          obscureText: _obscureConfirmPassword,
          textInputAction: TextInputAction.next,
          maxLength: SecurityValidators.maxPasswordLength,
          decoration: InputDecoration(
            labelText: 'CONFIRMAR CONTRASEÑA',
            counterText: '',
            suffixIcon: IconButton(
              icon: Icon(_obscureConfirmPassword ? Icons.visibility : Icons.visibility_off, size: 18),
              color: AppColors.textSecondary,
              onPressed: () => setState(() => _obscureConfirmPassword = !_obscureConfirmPassword),
            ),
          ),
          validator: (value) => value != _passwordController.text
              ? 'Las contraseñas no coinciden'
              : null,
        ),
        TextFormField(
          controller: _birthDateController,
          readOnly: true,
          onTap: _pickBirthDate,
          decoration: const InputDecoration(
            labelText: 'FECHA DE NACIMIENTO',
            suffixIcon: Icon(Icons.calendar_today, size: 16),
          ),
          validator: (value) =>
              (value == null || value.trim().isEmpty) ? 'Selecciona tu fecha de nacimiento' : null,
        ),
        DropdownButtonFormField<String>(
          initialValue: _country,
          decoration: const InputDecoration(labelText: 'PAÍS DE ORIGEN'),
          items: const [
            DropdownMenuItem(value: 'MX', child: Text('MÉXICO')),
            DropdownMenuItem(value: 'US', child: Text('ESTADOS UNIDOS')),
            DropdownMenuItem(value: 'ES', child: Text('ESPAÑA')),
            DropdownMenuItem(value: 'CO', child: Text('COLOMBIA')),
            DropdownMenuItem(value: 'AR', child: Text('ARGENTINA')),
            DropdownMenuItem(value: 'CL', child: Text('CHILE')),
            DropdownMenuItem(value: 'OTHER', child: Text('OTRO')),
          ],
          onChanged: (value) {
            if (value != null) setState(() => _country = value);
          },
          validator: (value) => value == null ? 'Selecciona tu país de origen' : null,
        ),
      ],
      footer: const Text(
        'AL REGISTRARTE, EL BACKEND TE ASIGNA UNA SESIÓN ACTIVA.',
        textAlign: TextAlign.center,
        style: TextStyle(color: AppColors.textSecondary, fontSize: 10, letterSpacing: 0.8),
      ),
    );
  }
}