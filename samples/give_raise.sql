    CREATE OR REPLACE PROCEDURE give_raise(p_dept_id IN NUMBER, p_percent IN NUMBER) IS
  v_count NUMBER := 0;
BEGIN
  FOR r IN (SELECT employee_id, salary FROM employees WHERE department_id = p_dept_id) LOOP
    UPDATE employees
       SET salary = r.salary * (1 + p_percent / 100)
     WHERE employee_id = r.employee_id;
    v_count := v_count + 1;
  END LOOP;
  DBMS_OUTPUT.PUT_LINE('Updated ' || v_count || ' employees');
  COMMIT;
END give_raise;